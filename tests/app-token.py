# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The App token action: three outcomes, a loud failure, and nothing printed.

Every workflow that read `BOT_ACCESS_TOKEN` or `ADMIN_TOKEN` now takes its
token from `.github/actions/app-token`. With an App configured it mints an
installation token itself, with openssl and curl: an RS256 JWT, the
installation for the repository, and the token. These run that shipped
shell against a key generated here and a fake GitHub on 127.0.0.1, which
checks the JWT's signature against the key's public half the way GitHub
does, so a JWT signed wrongly is refused here as it would be there.

The outcomes: an App token when both App inputs are set, the personal token
when they are not, and nothing when there is neither. A configured App that
cannot mint a token fails the step and never hands on the personal token,
which would hide the broken App. And neither the key, the JWT nor either
token is ever printed, apart from the one line that masks the App token.
"""

from __future__ import annotations

import base64
import http.server
import json
import re
import subprocess
import threading
import time
import urllib.parse

import pytest
from conftest import requires, workflow_step_shell

ACTION = ".github/actions/app-token/action.yml"
STEP = workflow_step_shell(ACTION, None, "mint")

pytestmark = [requires("openssl"), requires("curl"), requires("jq")]

APP_ID = "12345"
PAT = "ghp_" + "P" * 36
MINTED = "ghs_" + "M1n7" * 9


@pytest.fixture(scope="module")
def keys(tmp_path_factory):
    """The App's key, its public half for the fake GitHub, and a key of no App."""
    where = tmp_path_factory.mktemp("keys")
    for name in ("app", "stranger"):
        subprocess.run(["openssl", "genrsa", "-out", str(where / f"{name}.pem"), "2048"],
                       check=True, capture_output=True)
    subprocess.run(["openssl", "pkey", "-in", str(where / "app.pem"), "-pubout", "-out", str(where / "app.pub")],
                   check=True, capture_output=True)
    return {
        "app": (where / "app.pem").read_text(encoding="utf-8"),
        "stranger": (where / "stranger.pem").read_text(encoding="utf-8"),
        "public": where / "app.pub",
    }


def unb64(part: str) -> bytes:
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


class FakeGitHub:
    """The three endpoints the action calls, answering only a JWT the App's key signed."""

    def __init__(self, public_key, workdir):
        self.public_key = public_key
        self.workdir = workdir
        self.requests: list[dict] = []
        self.installations = [{"id": 7, "account": {"login": "someone"}}, {"id": 42, "account": {"login": "Octo"}}]
        self.installed = {"octo/app": 42, "octo/other": 42}
        self.mint = (201, {"token": MINTED, "expires_at": "2026-12-05T13:00:00Z"})
        self.url = ""

    def claims(self, jwt: str) -> dict | None:
        parts = jwt.split(".")
        if len(parts) != 3:
            return None
        signature = self.workdir / f"signature-{len(self.requests)}.bin"
        signature.write_bytes(unb64(parts[2]))
        checked = subprocess.run(
            ["openssl", "dgst", "-sha256", "-verify", str(self.public_key), "-signature", str(signature)],
            input=f"{parts[0]}.{parts[1]}".encode(), capture_output=True, check=False)
        if checked.returncode != 0:
            return None
        return {"header": json.loads(unb64(parts[0])), "claims": json.loads(unb64(parts[1]))}

    def answer(self, method: str, path: str, auth: str, body: str) -> tuple[int, object]:
        self.requests.append({"method": method, "path": path, "auth": auth, "body": body})
        scheme, _, jwt = auth.partition(" ")
        if scheme != "Bearer" or self.claims(jwt) is None:
            return 401, {"message": "A JSON web token could not be decoded"}
        route = urllib.parse.urlsplit(path).path
        if method == "GET" and route == "/app/installations":
            return 200, self.installations
        found = re.fullmatch(r"/repos/([^/]+)/([^/]+)/installation", route)
        if method == "GET" and found:
            installation = self.installed.get(f"{found[1]}/{found[2]}".lower())
            if installation is None:
                return 404, {"message": "Not Found"}
            return 200, {"id": installation, "account": {"login": found[1]}}
        if method == "POST" and re.fullmatch(r"/app/installations/42/access_tokens", route):
            return self.mint
        return 404, {"message": "Not Found"}


@pytest.fixture
def github(keys, tmp_path):
    fake = FakeGitHub(keys["public"], tmp_path)

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, method):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length).decode() if length else ""
            status, payload = fake.answer(method, self.path, self.headers.get("Authorization", ""), body)
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self.respond("GET")

        def do_POST(self):
            self.respond("POST")

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    fake.url = f"http://127.0.0.1:{server.server_address[1]}"
    yield fake
    server.shutdown()
    server.server_close()


def outputs(tmp_path) -> dict[str, str]:
    """What the step wrote to $GITHUB_OUTPUT, heredoc values included, as the next step reads it."""
    found: dict[str, str] = {}
    lines = (tmp_path / "_github_output").read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if "<<" in lines[i] and "=" not in lines[i]:
            name, delimiter = lines[i].split("<<", 1)
            end = lines.index(delimiter, i + 1)
            found[name] = "\n".join(lines[i + 1:end])
            i = end + 1
            continue
        name, _, value = lines[i].partition("=")
        found[name] = value
        i += 1
    return found


def mint(run_shell, github, *, app_id="", key="", token="", repositories="", permissions="", repo="octo/app"):
    return run_shell(STEP, env={
        "APP_ID": app_id,
        "PRIVATE_KEY": key,
        "FALLBACK": token,
        "REPOSITORIES": repositories,
        "PERMISSIONS": permissions,
        "GITHUB_REPOSITORY": repo,
        "GITHUB_REPOSITORY_OWNER": repo.split("/")[0],
        "GITHUB_API_URL": github.url,
    })


def calls(github) -> list[str]:
    return [f"{r['method']} {r['path']}" for r in github.requests]


class TestTheThreeOutcomes:
    def test_an_app_mints_an_installation_token_for_this_repository(self, run_shell, github, keys, tmp_path):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], token=PAT)
        assert result.returncode == 0, result
        assert outputs(tmp_path) == {"token": MINTED}
        assert calls(github) == ["GET /repos/octo/app/installation", "POST /app/installations/42/access_tokens"]
        assert json.loads(github.requests[1]["body"]) == {"repositories": ["app"]}

    def test_the_jwt_is_signed_by_the_key_names_the_app_and_lasts_ten_minutes(self, run_shell, github, keys):
        before = int(time.time())
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"])
        assert result.returncode == 0, result
        decoded = github.claims(github.requests[0]["auth"].split(" ", 1)[1])
        assert decoded is not None, "the JWT does not verify against the App's public key"
        assert decoded["header"] == {"alg": "RS256", "typ": "JWT"}
        claims = decoded["claims"]
        assert claims["iss"] == int(APP_ID)
        assert claims["exp"] - claims["iat"] == 600
        assert before - 61 <= claims["iat"] <= int(time.time()) - 59

    def test_a_client_id_is_sent_as_the_issuer_as_it_is(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id="Iv23liExampleId", key=keys["app"])
        assert result.returncode == 0, result
        assert github.claims(github.requests[0]["auth"].split(" ", 1)[1])["claims"]["iss"] == "Iv23liExampleId"

    def test_without_an_app_the_personal_token_is_handed_on_untouched(self, run_shell, github, tmp_path):
        result = mint(run_shell, github, token=PAT)
        assert result.returncode == 0, result
        assert outputs(tmp_path) == {"token": PAT}
        assert github.requests == []
        assert "::warning" not in result.output

    def test_with_neither_the_output_is_empty_so_the_jobs_own_fallback_applies(self, run_shell, github, tmp_path):
        result = mint(run_shell, github)
        assert result.returncode == 0, result
        assert outputs(tmp_path) == {"token": ""}
        assert github.requests == []
        assert result.output == ""

    @pytest.mark.parametrize("half", ["app-id", "private-key"])
    def test_half_an_app_warns_and_hands_on_the_personal_token(self, run_shell, github, keys, tmp_path, half):
        given = {"app_id": APP_ID} if half == "app-id" else {"key": keys["app"]}
        result = mint(run_shell, github, token=PAT, **given)
        assert result.returncode == 0, result
        assert outputs(tmp_path) == {"token": PAT}
        assert github.requests == []
        assert "::warning title=App token::" in result.output and f"{half} is set" in result.output


class TestABrokenAppFailsAndNeverFallsBack:
    def failed(self, result, tmp_path):
        assert result.returncode != 0, result
        assert "::error title=App token::" in result.output, result.output
        assert "token" not in outputs(tmp_path), "a broken App handed a token on"
        assert PAT not in result.output

    def test_a_key_github_refuses(self, run_shell, github, keys, tmp_path):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["stranger"], token=PAT)
        self.failed(result, tmp_path)
        assert "refused the App's credentials" in result.output
        assert "BOT_APP_PRIVATE_KEY" in result.output

    def test_an_app_not_installed_on_the_repository(self, run_shell, github, keys, tmp_path):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], token=PAT, repo="octo/elsewhere")
        self.failed(result, tmp_path)
        assert "not installed on octo/elsewhere" in result.output
        assert calls(github) == ["GET /repos/octo/elsewhere/installation"]

    def test_a_key_that_cannot_sign(self, run_shell, github, tmp_path):
        result = mint(run_shell, github, app_id=APP_ID, key="not a key", token=PAT)
        self.failed(result, tmp_path)
        assert "could not sign" in result.output
        assert github.requests == []

    def test_a_token_github_will_not_mint(self, run_shell, github, keys, tmp_path):
        github.mint = (422, {"message": "The permissions requested are not granted to this installation."})
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], token=PAT, permissions="administration:write")
        self.failed(result, tmp_path)
        assert "HTTP 422: The permissions requested are not granted" in result.output

    def test_an_api_it_cannot_reach(self, run_shell, github, keys, tmp_path):
        github.url = "http://127.0.0.1:9"
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], token=PAT)
        self.failed(result, tmp_path)
        assert "Could not reach" in result.output

    def test_an_app_id_that_is_not_one(self, run_shell, github, keys, tmp_path):
        result = mint(run_shell, github, app_id="12 34", key=keys["app"], token=PAT)
        self.failed(result, tmp_path)
        assert github.requests == []


class TestNothingSecretIsPrinted:
    def test_the_app_token_appears_only_in_the_line_that_masks_it(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], token=PAT)
        assert result.returncode == 0, result
        assert [line for line in result.output.splitlines() if MINTED in line] == [f"::add-mask::{MINTED}"]
        assert result.stdout.splitlines()[0] == f"::add-mask::{MINTED}", "something printed before the mask"

    def test_neither_the_key_nor_the_jwt_is_printed(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"])
        jwt = github.requests[0]["auth"].split(" ", 1)[1]
        assert jwt not in result.output
        for part in jwt.split("."):
            assert part not in result.output
        body = [line for line in keys["app"].splitlines() if line and "-----" not in line]
        assert not any(line in result.output for line in body)

    @pytest.mark.parametrize("key", ["app", "stranger"])
    def test_the_key_file_is_gone_when_the_step_ends(self, run_shell, github, keys, tmp_path, key):
        mint(run_shell, github, app_id=APP_ID, key=keys[key])
        assert list((tmp_path / "_runner_temp").iterdir()) == []

    def test_the_personal_token_is_never_printed(self, run_shell, github, keys):
        for given in ({}, {"app_id": APP_ID}, {"app_id": APP_ID, "key": keys["stranger"]}):
            result = mint(run_shell, github, token=PAT, **given)
            assert PAT not in result.output, given

    def test_the_jwt_reaches_curl_on_stdin_never_as_an_argument(self):
        uses = [line.strip() for line in STEP.splitlines() if re.search(r"\$\{?jwt\b", line)]
        assert uses == ["""out="$(printf 'header = "Authorization: Bearer %s"\\n' "$jwt" | curl "${args[@]}" "${api}$2" 2>/dev/null)" ||"""]
        assert "-K -" in STEP

    def test_the_key_file_is_written_only_for_its_owner(self):
        assert STEP.index("umask 077") < STEP.index("mktemp") < STEP.index('> "$key"')
        assert 'trap \'rm -f "$key"\' EXIT' in STEP


class TestWhatTheTokenReaches:
    def body(self, github) -> dict:
        return json.loads(github.requests[-1]["body"])

    def test_named_repositories_under_the_owner(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], repositories="app, other")
        assert result.returncode == 0, result
        assert self.body(github) == {"repositories": ["app", "other"]}

    def test_owner_and_name_together(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], repositories="octo/other")
        assert result.returncode == 0, result
        assert calls(github)[0] == "GET /repos/octo/other/installation"
        assert self.body(github) == {"repositories": ["other"]}

    def test_two_owners_are_refused(self, run_shell, github, keys, tmp_path):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], repositories="app someone/else")
        assert result.returncode != 0 and "more than one owner" in result.output
        assert github.requests == []

    def test_every_repository_of_the_owner(self, run_shell, github, keys, tmp_path):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], repositories="*")
        assert result.returncode == 0, result
        assert calls(github) == ["GET /app/installations?per_page=100&page=1",
                                 "POST /app/installations/42/access_tokens"]
        assert self.body(github) == {}
        assert outputs(tmp_path) == {"token": MINTED}

    def test_every_repository_of_an_owner_the_app_is_not_installed_for(self, run_shell, github, keys, tmp_path):
        github.installations = [{"id": 7, "account": {"login": "someone"}}]
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], repositories="*")
        assert result.returncode != 0
        assert "not installed on any repository of octo" in result.output
        assert "token" not in outputs(tmp_path)

    def test_permissions_narrow_the_token(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"],
                      permissions="administration:read, pull-requests:write")
        assert result.returncode == 0, result
        assert self.body(github) == {"repositories": ["app"],
                                     "permissions": {"administration": "read", "pull_requests": "write"}}

    def test_a_permission_that_is_not_a_pair_is_refused(self, run_shell, github, keys):
        result = mint(run_shell, github, app_id=APP_ID, key=keys["app"], permissions="administration")
        assert result.returncode != 0 and "not a name:level pair" in result.output
        assert github.requests == []
