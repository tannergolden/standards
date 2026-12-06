<!--
title: '🔐 SECURITY & SECRETS'
description: 'How every repository on this account keeps secrets out of its code, limits access, scans each change, designs secure software and handles vulnerability reports. Read it before you handle a credential, set up a pipeline or answer a report.'
type: standard
keywords: [credentials, secret scanning, code scanning, oidc, 2fa, owasp, threat modeling, vulnerability disclosure]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔐 SECURITY & SECRETS

<a name="top"></a>

**How every repository on this account guards its secrets, its code and its users.**

_A leaked secret is revoked first: deleting it takes nothing back._

</div>

---

## 💡 What It Covers

Every repository on this account follows this standard, and so does everyone who works in one. It
covers secrets, access, the checks every change passes, secure design, and vulnerability reports.
[Repository Settings](Repository-Settings.md) switches each security feature on; this standard says
what each one is for and what to do when it raises an alert.

These ideas run through every rule below:

- **A secret is worth little to whoever finds it**: it opens only what its job needs, expires, and
  is revoked the moment it leaks.
- **Every change is scanned before it merges**, for secrets and for flaws.
- **Flaws are designed out early**, and one found later is reported in private and fixed by a
  deadline.

> [!NOTE]
> GitHub offers some of the features below only to public repositories, or only on a paid plan.
> Where a rule rests on one, it also says how a private repository meets the rule.

---

## 🔐 Keeping Secrets

A secret is anything that grants access or proves identity. Passwords, tokens, API keys, private
keys and connection strings that hold a password are all secrets.

### Where A Secret Never Goes

- **In code or a commit**, on any branch of any repository, private ones included. Git keeps every
  commit, and every clone and fork keeps its own copy.
- **In an issue, a pull request, a comment, a discussion or a wiki**, where everyone with read
  access sees it.
- **In a log, an error message or a test's code.** A test uses a placeholder that works nowhere, or
  reads a credential that reaches only test systems, stored like any other secret.
- **On a command line**, where other processes and your shell's history can read it.
- **In a message.** A chat, an email, a text or an AI prompt can be stored where you cannot delete
  it. [Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets out what an AI tool
  may read.

A repository that needs settings commits a `.env.example` file of placeholders, and its
`.gitignore` keeps the real `.env` file out of every commit.

### Where A Secret Lives

| Where                        | For               | How                                                                                                |
| :--------------------------- | :---------------- | :------------------------------------------------------------------------------------------------- |
| **A secret manager**         | A running service | The service fetches its secrets at run time, under its own identity, so they never pass through CI |
| **GitHub encrypted secrets** | A workflow        | An environment secret, which only jobs in that environment can read, from the branches it allows   |
| **Your own machine**         | Your own work     | A password manager or the system keychain, or a `.env` file that `.gitignore` excludes             |

GitHub Free offers environments only to public repositories, so a private repository on that plan
keeps a repository secret instead.

Every secret also follows these rules:

- **One purpose in one environment**, so a leak in one place opens nothing else. A test or preview
  environment never holds a production secret.
- **Recorded by name, never by value**: each secret's owner, purpose, scope and location are
  written down where its maintainers can find them.
- **Generated, never made up**: issued by its provider, or made by a cryptographically secure
  random generator.
- **Short-lived wherever the provider allows.** Prefer a credential that expires on its own, or
  serves one use, over a static key.
- **Rotated on a schedule its risk sets**: the more it reaches and the more places hold it, the
  shorter the schedule. Automate rotation where the provider allows it.
- **Revoked once nothing needs it**, and at once on any suspicion that it leaked.
- **Kept outside what it recovers, where recovery needs it.** The credentials a disaster recovery
  uses live apart from the systems and accounts they restore, with an offline copy only the owner
  can reach, so the disaster that takes production cannot take them.
  [Performance & Reliability](Performance-&-Reliability.md) sets the recovery plan.

### Secrets In CI

- **A workflow reaches a cloud provider through OpenID Connect (OIDC), never a stored key.** The
  provider trusts the job's identity token and issues an access token that lasts one job.
- **The provider's trust condition names this repository and the environment or branch that may
  deploy**, so no other repository can obtain a token.
- **Publish a package by trusted publishing wherever its registry offers it.** The registry trusts
  the workflow's OIDC identity and issues a short-lived token for the publish, so no long-lived
  registry token is stored.
- **Store only the secrets a workflow uses.** Anyone with write access to a repository can read
  every secret stored in it.
- **Pass a secret only to the step that needs it**, never to a whole job or workflow.
- **Store one value per secret.** Log masking looks for the exact value, so a structured secret,
  such as JSON, can slip through in parts.
- **Mask any value derived from a secret** with `::add-mask::` before anything prints it.
- **Treat masking as a safety net, not a guarantee.** A secret that shows up in a log is deleted
  from it and handled as a leak, as [When A Secret Leaks](#-when-a-secret-leaks) sets out.

How a workflow is written, pinned and given its permissions belongs to
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md).

---

## 🔑 Tokens & Access

Every token, key and account gets the least access, and the shortest life, that still does its job.

### Tokens

| Task                                    | Use                                                               | Why                                                                             |
| :-------------------------------------- | :---------------------------------------------------------------- | :------------------------------------------------------------------------------ |
| A workflow acting on its own repository | `GITHUB_TOKEN`, with only the permissions the job needs           | GitHub creates it for each job, and it expires when the job ends                |
| Automation across repositories          | A GitHub App                                                      | Its permissions are fine-grained, its tokens short-lived, and no person owns it |
| A script you run as yourself            | A fine-grained personal access token, with an expiry              | It reaches only the repositories and permissions you choose                     |
| A server that reads one repository      | A read-only deploy key                                            | It reaches one repository, but never expires, so remove it once unused          |
| Git and the GitHub API on your machine  | GitHub CLI, or a credential helper such as Git Credential Manager | They sign you in and keep the credential, so you never paste a token            |

- **Give every token the fewest permissions and repositories that work, and an expiry.** Revoke it
  when its task ends.
- **Use a classic personal access token only where no other kind works.** It reaches every
  repository you can.

### Accounts

- **Everyone with write access signs in with a passkey or two-factor authentication (2FA).** Prefer
  a passkey: the browser will not use it on a lookalike site, while a code from a text or an app
  can be phished.
- **Keep a second 2FA method and your recovery codes** where you can reach them without the first.
  GitHub Support cannot restore an account whose 2FA and recovery methods are lost.
- **Give write access only to those who need it**, and remove it, with any deploy key, app or token,
  once their work ends.
- **Sign every commit**, as [Conventional Commits](../distribution/Conventional-Commits.md) sets
  out, so GitHub can verify whose key made it.

Only an organization can make its members use 2FA, so on this personal account it is a condition of
being given write access.

---

## ✅ Checking Every Change

### Scanning For Secrets

- **Secret scanning and push protection are on wherever GitHub offers them**, as
  [Repository Settings](Repository-Settings.md) sets out. Secret scanning raises an alert for each
  secret it finds, and push protection blocks a push that holds one.
- **Keep push protection for your own account on**, as GitHub sets it by default, so your pushes to
  every public repository are checked.
- **A secret scanner, such as gitleaks, also runs in a pre-commit hook and in CI on every pull
  request.** Push protection blocks only the patterns GitHub identifies most reliably, and a private
  repository on this account has no GitHub secret scanning at all.
- **Fix a blocked push; never bypass it for a real secret.** Take the secret out of the commits,
  then push again. Bypass the block only for a false positive or a test value.
- **Handle every secret scanning alert as a leak**, as
  [When A Secret Leaks](#-when-a-secret-leaks) sets out, unless it is a false positive or a test
  value. Close those with that reason and a comment that says why.

### Scanning For Flaws

- **Code scanning runs on every pull request**, and on the default branch after each merge.
- **A public repository uses GitHub code scanning**, set up as
  [Repository Settings](Repository-Settings.md) sets out. Default setup skips pull requests from
  forks, so a repository that accepts them needs advanced setup.
- **A private repository runs a static analysis tool for its languages in CI.** GitHub sells code
  scanning for private repositories only on its Team and Enterprise plans, and CodeQL's license does
  not cover private code without one.
- **Fix every alert, or dismiss it with its reason and a comment that says why.** A pull request
  with an open high or critical alert does not merge.

Vulnerable dependencies are found and updated as [Dependency Management](Dependency-Management.md)
sets out. The checks a pull request must pass are required by
[Branch Protection](Branch-Protection.md).

### Testing For Security

- **Test security controls as features.** Sign-in, access control and input handling each have
  tests that try what an attacker would, such as another user's record or a malformed input.
- **Fuzz code that parses untrusted input**, such as a file format, a protocol or a deserializer.
  Attackers fuzz too, so keep fuzzing it as it changes, and turn each crash into a fixed test.

How tests are written and run belongs to [Testing Strategy](../distribution/Testing-Strategy.md).

---

## 🧯 When A Secret Leaks

A secret has leaked once it reaches a place others can read, such as a pushed commit, a log, an
issue or a message. Deleting it, there or in a later commit, takes nothing back: clones, forks,
cached views and pull requests keep copies. Act in this order:

1. **Revoke it** at the provider that issued it, at once, so it works nowhere.
2. **Replace it** with a freshly issued secret everywhere the old one was used, and confirm that
   nothing still uses the old one.
3. **Check what it was used for**, in the provider's logs, from the moment it leaked until it was
   revoked. Any use you cannot account for makes it a security incident, handled as
   [Incident Response & Postmortems](Incident-Response-&-Postmortems.md) sets out.
4. **Remove it from where it leaked**: delete the log, edit the comment, and close the secret
   scanning alert as revoked. Rewrite a topic branch to drop it before it merges, and push with
   `--force-with-lease`. A revoked secret that reached a long-lived branch stays in its history:
   [Branch Protection](Branch-Protection.md) allows rewriting that history only for a legal or
   privacy reason.
5. **Close the gap it came through**: a `.gitignore` entry, a scanner rule, a masked value or a
   different way of delivering the secret.

> [!CAUTION]
> A secret is never safe because its commit, comment or log is gone. Until it is revoked, anyone
> who copied it can use it.

---

## 🧱 Designing Secure Software

### Following OWASP

- **The [OWASP Top 10](https://owasp.org/www-project-top-ten/) is the floor.** Everyone who writes
  code on this account knows its risks and checks each change against them. It is an awareness
  document, so checking starts there and does not end there.
- **The [OWASP Application Security Verification Standard (ASVS)](https://asvs.owasp.org/) sets the
  requirements**, at the level an application's risk calls for:
  - **Level 1**, the minimum, for every application.
  - **Level 2**, which ASVS says most applications should aim for, for any application with user
    accounts or other people's data.
  - **Level 3** for an application whose failure would do the most harm, such as one that moves
    money.
- **Cite an ASVS requirement with its version**, as ASVS asks:
  `v<version>-<chapter>.<section>.<requirement>`, since a number can change between versions.

### Threat Modeling

A change gets a threat model before it is built if it adds a component, a trust boundary or an
outside input. So does a change to sign-in, access control, cryptography, secrets or the flow of
personal data. Work through the four questions of the
[Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/):

1. **What are we working on?** Draw a data flow diagram: the processes, data stores, data flows and
   outside entities, and the trust boundaries between them.
2. **What can go wrong?** Walk each element, and each flow that crosses a boundary, through STRIDE:
   spoofing, tampering, repudiation, information disclosure, denial of service and elevation of
   privilege.
3. **What are we going to do about it?** Mitigate, eliminate or transfer each threat, or accept it
   with a reason. Each mitigation becomes a requirement or a test.
4. **Did we do a good enough job?** Check the model against what was built. Keep it beside the
   design it covers, and update it when the design changes.

Personal data, and how it is handled, belongs to
[Privacy & Data Handling](Privacy-&-Data-Handling.md).

### Input & Output

- **Validate every input on the server, at every trust boundary**, whatever a client checked first:
  its form, then whether its value makes sense. Accept only what an allowlist defines, and reject
  the rest rather than repair it.
- **Encode output for where it lands**: HTML, an attribute, JavaScript, a URL or CSS. Prefer a
  framework or template engine that encodes by default, and review every place that turns it off.
- **Reach a database, a shell or any other interpreter only through a parameterized interface.**
  Never build a query or a command by joining strings with input.
- **Use all three.** Validation never replaces encoding or a parameterized interface.

### Secure By Default

- **Ship with the safest settings on**, so a user who changes nothing is protected. Ship no default
  or shared password: each install sets its own.
- **Offer multi-factor authentication wherever there are accounts**, at no extra cost.
- **Prefer a design that removes a whole class of flaw** over fixing its instances one by one.
  Parameterized queries guard against SQL injection, templates that encode by default against
  cross-site scripting, and memory-safe languages against memory corruption.
- **Never write your own cryptography.** Use a maintained, widely used library, a cryptographically
  secure random generator for anything secret, and TLS that checks certificates on every connection.

---

## 📬 Handling Vulnerability Reports

A vulnerability is reported in private, fixed in private, and disclosed once users can protect
themselves.

### Taking Reports

- **Reports arrive through private vulnerability reporting**, which
  [Repository Settings](Repository-Settings.md) turns on in every public repository. Anyone can then
  report a flaw without making it public.
- **The account's [`.github` repository](https://github.com/tannergolden/.github) serves the
  security policy** to every repository without its own. The policy says where to report, what to
  include and what happens next.
- **Every maintainer watches the security alerts of each repository they maintain.** GitHub tells
  a maintainer about a report only if they watch the repository's activity or its security alerts.
- **Never discuss an unfixed vulnerability in public**: no issue, pull request, commit message or
  release note names it before the fix ships. In a public repository, fix it in the advisory's
  temporary private fork.

### Response Times

Each clock starts when the report arrives.

- **Acknowledge it within 2 days**, in the report.
- **Assess it within 7 days**: confirm or decline it, and set its severity with the
  [Common Vulnerability Scoring System (CVSS)](https://www.first.org/cvss/v4.0/specification-document).
- **Release a fix or a mitigation** within 7 days for a critical vulnerability or one under attack.
  Allow 30 days for high, 60 for medium (moderate, on GitHub) and 90 for low.
- **Keep the reporter informed** at each step, and agree any delay with them before its deadline.

### Disclosure

- **Publish a security advisory when users must act**, such as to update or change a setting. It
  names the affected and fixed versions, the severity and any workaround, and credits the reporter
  unless they decline.
- **Request a CVE identifier through the advisory**, so users and their tools can track it.
- **Publish it once the fix is released.** If no fix exists by the date agreed with the reporter,
  publish it then, with a workaround.
- **Say in the release notes that the release fixes a vulnerability**, and link the advisory, as
  [Releases & Versioning](../distribution/Releases-&-Versioning.md) sets out.

A private repository has neither private vulnerability reporting nor advisories. Its reports arrive
as the security policy directs, and its maintainers tell everyone with access when they must act.

### After The Fix

- **Look for the same flaw elsewhere**, in this repository and the account's others, and fix every
  instance.
- **Add a check that catches it from then on**: a test, a scanner rule or a lint rule.
- **Handle an exploited vulnerability as a security incident too**, as
  [Incident Response & Postmortems](Incident-Response-&-Postmortems.md) sets out.

---

## 🔗 See Also

- [Repository Settings](Repository-Settings.md): where each security feature is switched on.
- [Branch Protection](Branch-Protection.md): the rulesets, their required checks, and who may
  rewrite a long-lived branch.
- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): how a
  workflow is written, pinned and given its permissions.
- [Dependency Management](Dependency-Management.md): vulnerable dependencies and their updates.
- [Conventional Commits](../distribution/Conventional-Commits.md): signed and signed-off commits.
- [Testing Strategy](../distribution/Testing-Strategy.md): how tests, fuzzing included, are written
  and run.
- [Releases & Versioning](../distribution/Releases-&-Versioning.md): release notes, and publishing
  a package from CI.
- [Incident Response & Postmortems](Incident-Response-&-Postmortems.md): when a leak or a flaw is
  used against you.
- [Privacy & Data Handling](Privacy-&-Data-Handling.md): personal data.
- [Observability](Observability.md): which security events to log, and keeping secrets out of every
  signal.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): what an AI tool may read
  and do.

The sources behind it:

- GitHub Docs on secrets:
  [Secret Scanning](https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning),
  [Push Protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection),
  [Secrets](https://docs.github.com/en/actions/concepts/security/secrets),
  [Managing Environments For Deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments),
  [Secure Use Reference](https://docs.github.com/en/actions/reference/security/secure-use),
  [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) and
  [Removing Sensitive Data From A Repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
- GitHub Docs on access:
  [The `GITHUB_TOKEN`](https://docs.github.com/en/actions/concepts/security/github_token),
  [Keeping Your API Credentials Secure](https://docs.github.com/en/rest/authentication/keeping-your-api-credentials-secure),
  [Managing Your Personal Access Tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens),
  [Managing Deploy Keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys),
  [About Two-Factor Authentication](https://docs.github.com/en/authentication/securing-your-account-with-two-factor-authentication-2fa/about-two-factor-authentication)
  and [About Passkeys](https://docs.github.com/en/authentication/authenticating-with-a-passkey/about-passkeys).
- GitHub Docs on scanning:
  [About GitHub Advanced Security](https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security),
  [Configuring Default Setup For Code Scanning](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configure-code-scanning),
  [About Setup Types For Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/setup-types),
  [Triaging Code Scanning Alerts In Pull Requests](https://docs.github.com/en/code-security/how-tos/manage-security-alerts/manage-code-scanning-alerts/triage-alerts-in-pull-requests)
  and the [CodeQL CLI License](https://github.com/github/codeql-cli-binaries/blob/HEAD/LICENSE.md).
- GitHub Docs on reports:
  [Configuring Private Vulnerability Reporting For A Repository](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository),
  [Repository Security Advisories](https://docs.github.com/en/code-security/concepts/vulnerability-reporting-and-management/repository-security-advisories),
  [Coordinated Disclosure Of Security Vulnerabilities](https://docs.github.com/en/code-security/concepts/vulnerability-reporting-and-management/coordinated-disclosure)
  and [Creating A Default Community Health File](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file).
- OWASP: the [OWASP Top 10](https://owasp.org/www-project-top-ten/), the
  [ASVS](https://asvs.owasp.org/), and the cheat sheets on
  [Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html),
  [Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html),
  [Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html),
  [Cross Site Scripting Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html),
  [Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_Cheat_Sheet.html),
  [Cryptographic Storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
  and [Vulnerability Disclosure](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html).
- The [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/).
- Trusted publishing, from its registries:
  [PyPI's Trusted Publishers](https://docs.pypi.org/trusted-publishers/) and
  [npm's Trusted Publishing](https://docs.npmjs.com/trusted-publishers/).
- [NIST SP 800-218, the Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final).
- [CISA Secure By Design](https://www.cisa.gov/securebydesign) and its
  [Secure By Design Pledge](https://www.cisa.gov/securebydesign/pledge).
- OpenSSF: the [Scorecard Checks](https://github.com/ossf/scorecard/blob/HEAD/docs/checks.md) and
  the [Coordinated Vulnerability Disclosure Guide For Maintainers](https://github.com/ossf/oss-vulnerability-guide/blob/HEAD/maintainer-guide.md).
- FIRST's [CVSS Specification](https://www.first.org/cvss/v4.0/specification-document) and Google
  Project Zero's
  [Vulnerability Disclosure Policy](https://projectzero.google/vulnerability-disclosure-policy.html).

---

<div align="center">

**Kept out of the code, scoped to the job, revoked on sight.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
