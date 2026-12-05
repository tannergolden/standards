# --- Developer Entry Points ---
#
# Five documents, the contributor-welcome message this repository posts to
# first-time contributors, and two script docstrings all told the reader to
# run `make lint`, `make test`, `make lint-docs`, `make docs-index` and
# `make check-types`. None of them existed. Following the instructions
# produced "No targets specified and no makefile found".
#
# That mattered more than a broken command usually would, because
# `check-type-parity.py` says plainly that there is no CI job to hang it on
# and `make check-types` is how you run it. The only protection against the
# commit-type list drifting was a command that did not exist.
#
# WHAT BELONGS HERE: the commands a person or a gate runs. No logic. Every
# target is a one-line call into `.github/scripts/` or to a checker, so this
# file cannot drift away from what the scripts actually do, and a release
# runs the same entry points a contributor does rather than its own private
# copy of them.
#
# `ci.yml` resolves a stage to `make <stage>` when a repository defines one,
# so these names are the ones a consuming repository would use too. No
# workflow runs on this repository's pushes or pull requests: `make check`
# is the proof, on a machine before a push and in Cut Release before a tag,
# and the names stay aligned with `ci.yml`'s deliberately.
#
# ---

.PHONY: help setup lint lint-fix lint-docs lint-format lint-workflows test check docs-index check-types check-config

help: ## Show the available targets
	@grep -hE '^[a-z][a-z-]*:.*?## ' $(MAKEFILE_LIST) \
		| sort \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

# Every checker comes from tannergolden/environment, at the version its
# toolchain pins: the development container is its image, and Cut Release
# installs the same toolchain. Nothing here pins one, so this only says what
# is missing.
setup: ## Check every tool `make check` runs is on PATH, as the development container has them
	@missing=""; for tool in ruff pytest prettier actionlint zizmor; do command -v $$tool >/dev/null 2>&1 || missing="$$missing $$tool"; done; \
	if [ -n "$$missing" ]; then \
		echo "Missing:$$missing. Work in the development container, or, on Linux, run toolchain/install.sh --user from a checkout of tannergolden/environment." >&2; \
		exit 1; \
	fi

lint: ## Lint the Python scripts, with the rules declared in .ruff.toml
	ruff check .

lint-fix: ## Apply the lint fixes ruff can make automatically
	ruff check --fix .

# The generators are the gate. Each reports drift and changes nothing, so
# this target is safe to run anywhere, and `make check` runs it.
lint-docs: ## Fail when a generated document, a document's frontmatter, the commit-type list or a shared config has drifted
	python3 .github/scripts/update-doc-indexes.py --check --tree
	python3 .github/scripts/update-label-docs.py --check
	python3 .github/scripts/check-frontmatter.py
	python3 .github/scripts/check-type-parity.py
	python3 .github/scripts/check-config-parity.py

lint-format: ## Check formatting against the published Prettier config
	prettier --config config/prettierrc.json --ignore-path config/prettierignore --check "**/*.{md,yml,yaml,json,js}"

# The two linters `lint-workflows.yml` runs in a calling repository, over
# what this one publishes: the workflows, the actions and the forwarders.
#
# zizmor's online audits check each pinned action against its repository,
# and need GH_TOKEN to hold a token that can read those repositories. A
# sandbox's token often cannot, and zizmor then fails outright rather than
# skip them, so the default is the audits that need no network.
# `make lint-workflows ZIZMOR_FLAGS=` runs every audit, as Cut Release does.
ZIZMOR_FLAGS ?= --offline

lint-workflows: ## Lint the workflows and actions with actionlint and zizmor
	actionlint
	zizmor $(ZIZMOR_FLAGS) --no-progress --persona=pedantic --config config/zizmor.yml .github/workflows .github/actions actions

test: ## Run the test suite
	python3 -m pytest

# Everything that proves a change here, in the order that fails fastest.
# Cut Release runs this target before it tags a version of these standards,
# so a commit that fails it cannot become `v1`.
check: lint lint-docs lint-format lint-workflows test ## Run every check: what Cut Release runs before it tags

docs-index: ## Regenerate every machined index and label table in place
	python3 .github/scripts/update-doc-indexes.py --tree --write
	python3 .github/scripts/update-label-docs.py

check-types: ## Check the Conventional Commit type list agrees everywhere
	python3 .github/scripts/check-type-parity.py

check-config: ## Check the root editor and markdownlint configs match the golden path template's
	python3 .github/scripts/check-config-parity.py
