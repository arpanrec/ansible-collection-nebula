# AGENTS.md

Guidance for AI coding agents working in this repository.

`arpanrec.nebula` is an Ansible collection of roles that install and configure software: user-space CLI tools (Node.js,
pnpm, Go, uv, Bun, Terraform, Vault, gitleaks, betterleaks, shfmt, turso and others) and host services (Gitea,
PostgreSQL, SSH hardening, user creation, patching). Python 3.12-3.14, managed with uv.

The repository's skills are in `.agents/skills/` (`.claude/skills` links there): load `add-cli-tools` before
adding, renaming or extending a tool role. Its essentials are repeated below.

## Commands

Set up once: `uv sync` (it installs the `dev` dependency group), and `git config core.hooksPath .git-hooks` (betterleaks pre-commit scan).

Run from the repository root; CI runs the same commands:

```bash
uv run --no-progress --frozen --no-sync --offline ansible-lint
uv run --no-progress --frozen --no-sync --offline yamllint .
uv run --no-progress --frozen --no-sync --offline black --check $(git ls-files '*.py')
uv run --no-progress --frozen --no-sync --offline isort --check-only $(git ls-files '*.py')
uv run --no-progress --frozen --no-sync --offline mypy $(git ls-files '*.py')
uv run --no-progress --frozen --no-sync --offline pylint $(git ls-files '*.py')
uv run --no-progress --frozen --no-sync --offline antsibull-docs lint-collection-docs . --plugin-docs
# Test one role (needs Docker/Podman and internet access):
uv run --no-progress --frozen --no-sync --offline molecule test -s role.<name>.docker
```

Prettier formats Markdown, YAML and JSON (`.prettierrc.mjs`).

Python in `plugins/` imports itself as `ansible_collections.arpanrec.nebula.plugins...`. For mypy/LSP to resolve that,
symlink `plugins/` into `.venv/lib/python3.*/site-packages/ansible_collections/arpanrec/nebula/` (see `DEVELOPMENT.md`).

## Architecture

| Path                                             | What it holds                                                                                                                          |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| `roles/<name>/`                                  | One role: `defaults/`, `vars/`, `tasks/` (`main.yml`, usually `prerequisites.yml`), `meta/`, `README.md`                               |
| `plugins/lookup/version_db.py`                   | The `arpanrec.nebula.version_db` lookup, which resolves a tool's version, download link and checksum                                   |
| `plugins/module_utils/version_db/`               | One module per tool, `models.py` (the `SupportedApps` enum), `grs.py`/`gtrs.py` (GitHub/Gitea release tag search)                      |
| `plugins/modules/`, `plugins/filter/`            | Collection modules and filters                                                                                                         |
| `molecule/role.<name>.docker/`                   | The Docker molecule scenario for a role: `molecule.yml`, `converge.yml`, and where needed `Dockerfile.j2`, `prepare.yml`, `verify.yml` |
| `playbooks/`                                     | `server_workspace.yml` (user tools, one tagged `include_role` each) and `cloudinit.yml`, each with a `.md`                             |
| `.github/workflows/`                             | A `molecule_test_role_<name>.yml` for each tested role, the linters, gitleaks and the release                                          |
| `README.md`, `DEVELOPMENT.md`, `CHANGELOG.md`    | The role index, the development notes, and the generated changelog                                                                     |
| `pyproject.toml`, `uv.lock`, `requirements*.yml` | Python dependencies pinned for uv, and the Ansible collection and role dependencies                                                    |

- **`version_db` lookup** (`plugins/lookup/version_db.py`) is how tool roles get a version, download URL and checksum:
  `lookup('arpanrec.nebula.version_db', '<tool>', <tool>_rv_version=...)`. `fetch_latest_version` means newest stable
  release. It reads `ansible_architecture`, so the role must gather facts. The logic lives in
  `plugins/module_utils/version_db/`: one module per tool, the `SupportedApps` enum in `models.py`, a `match` dispatch
  in `__init__.py`, and shared GitHub (`grs.py`) / Gitea (`gtrs.py`) release-tag search. A new tool touches all of
  these plus the lookup's `DOCUMENTATION` list of supported terms.
- **Roles** (`roles/<name>/`): `defaults/` (user settings), `vars/` (internals), `tasks/main.yml` (usually including
  `prerequisites.yml`), `meta/`, `README.md`. User-space roles refuse to run as root, check for `tar`/`unzip` when they unpack an archive, cache
  downloads in `~/.cache/nebula/<name>`, and install to `~/.local/bin` or `~/.local/share/<name>`.
- **Tests**: each tested role has a Docker molecule scenario at `molecule/role.<name>.docker/` (`molecule.yml`, `converge.yml`,
  usually `verify.yml`, and a `Dockerfile.j2` or `prepare.yml` where it needs one) and a workflow at
  `.github/workflows/molecule_test_role_<name>.yml`. `role.graalvm.docker` runs the `java` role with GraalVM. The
  sequence is `syntax`, `destroy`, `dependency`, `create`, `converge`, `verify`, `idempotence`, `destroy`: a second
  converge must report no changes, so always-run tasks need `changed_when: false` or must be idempotent.
- **Playbooks**: `playbooks/server_workspace.yml` (one tagged `include_role` per user tool) and `cloudinit.yml`, each
  with a matching `.md`.
- A role change usually has to be mirrored in: the role `README.md`, root `README.md` role index, `server_workspace.yml`
  and its `.md`, the molecule scenario, and the workflow.

## Conventions

- Always use FQCNs for modules, filters, tests and lookups, and pass arguments by name. Check a filter's real
  parameter names with `ansible-doc -t filter <fqcn>`; wrong names only fail at render time.
- Task names: `Role | Sub-task | Detail`, Title Case, no trailing period, no Jinja. Tasks inside `block`/`rescue`/
  `always` repeat the block's name prefix.
- User settings: `<role>_rv_<setting>` in `defaults/main.yml`. Internals: `__<role>_rv_<value>` in `vars/main.yml` or
  via `register`/`set_fact`; never mention them in READMEs or other docs.
- YAML starts with `---`, 4-space indent under sequence items, 120-column lines. Python: black + isort at 120 columns.
- Docs describe only what exists now and never mention AI-agent files or skills.
- Commits follow Conventional Commits (e.g. `feat: add shfmt and turso roles`).

## Adding a CLI tool role

A tool role installs one CLI into the current user's home from a GitHub release. Do every step in one change.

1. **Inspect the release first** (release page or `https://api.github.com/repos/<owner>/<repo>/releases`): tag format
   and prefix (prefixes keep out other packages' tags, e.g. pnpm's `pnpr@...`), Linux x86_64/aarch64 asset names and
   their architecture spelling, archive type (`.tar.gz` → `tar`, `.zip` → `unzip`) and contents (download one and
   list it), whether a checksum file is published, and whether the binary works through a symlink. Then copy the
   closest role:

    | Release shape                                         | Copy          |
    | ----------------------------------------------------- | ------------- |
    | `.tar.gz` with one binary and a `checksums.txt`       | `betterleaks` |
    | `.zip` with a folder holding the binary plus an alias | `bun`         |
    | `.tar.gz` with a binary and files it needs next to it | `pnpm`        |
    | `.tar.gz` of a whole runtime that other tools run on  | `nodejs`      |

2. **Lookup**: create `plugins/module_utils/version_db/<tool>.py` from `betterleaks.py` or `bun.py` (repo, tag prefix,
   arch map, download link, version from the `<tool>_rv_version` kwarg; `_checksum` = `sha256:<checksums URL>` when
   available; `_extras` for things like the folder name inside the archive). Add `<TOOL> = "<tool>"` to
   `SupportedApps` and its docstring list, a `case` branch with a local import in `get_version`, and the name in the
   lookup's `description`. `github_release_tag_search` already skips pre-releases and non-prefixed tags. Python must
   pass black, isort, strict mypy, pylint and pyright, and use relative imports between sibling modules.
3. **Role** `roles/<tool>/`:
    - `defaults/main.yml`: `<tool>_rv_executable_bin_path` (`~/.local/bin/<tool>`), `<tool>_rv_tmp_download_dir`
      (`~/.cache/nebula/<tool>`), `<tool>_rv_version` (`fetch_latest_version`), plus `<tool>_rv_install_path` if it needs its
      own directory.
    - `vars/main.yml`: `__`-prefixed archive path built from the resolved version, so a new version re-downloads.
    - `meta/main.yml`: namespace `arpanrec`, author, one-line description, license `MIT`, `min_ansible_version: "2.10"`.
    - `tasks/prerequisites.yml`: fail as `root`, check `tar`/`unzip`, gather facts.
    - `tasks/main.yml`: import prerequisites, create the bin dir, resolve via the lookup, `stat` the cached archive,
      download in a `block` whose `rescue` deletes the partial file and fails, then unpack and install (temp dir +
      copy the binary, or unpack into the install path and link when it ships sibling files).
    - Idempotence: skip the download when the archive is cached; install with `copy` or only when the installed
      version differs; always-run tasks set `changed_when: false`.
4. **Molecule**: copy `molecule/role.betterleaks.docker/`, rename; install `tar`/`unzip` and runtime deps in
   `Dockerfile.j2`; `verify.yml` resolves the version via the lookup, runs `<tool> --version` with the install dir on
   `PATH`, and asserts it matches.
5. **Workflow**: copy `.github/workflows/molecule_test_role_betterleaks.yml` to `molecule_test_role_<tool>.yml`, rename,
   and set `paths` to the workflow, `molecule/role.<tool>.docker/**`, `roles/<tool>/**`,
   `plugins/module_utils/version_db/<tool>.py` and the shared lookup files already listed. Keep pinned action versions.
6. **Docs**:
    - `roles/<tool>/README.md`: what it installs and from where, supported architectures, checksum situation, a
      variable table (name, type, required, default, example, description), and the molecule command.
    - Root `README.md`: `- [Name (<tool>)](/roles/<tool>/README.md)` in the role list.
    - `playbooks/server_workspace.md`: `- [Name](../roles/<tool>/README.md) -> <tool>` in the enabled-by-default list.
    - `playbooks/server_workspace.yml`: an `include_role` task `Server Workspace | Include Role | User Apps | <Name>`
      with the `<tool>` tag (also applied to the role), after the last tool.
7. **Check**: ansible-lint, yamllint, the Python checks, Prettier on changed Markdown/YAML/JSON, and
   `molecule test -s role.<tool>.docker` (say so if Docker was unavailable). Don't touch `CHANGELOG.md`, `galaxy.yml`
   or `pyproject.toml` versions. Suggested commit: `feat(<tool>): add <tool> role`, body listing the lookup entry, role,
   scenario, workflow and docs.

## Releases

Never hand-edit versions. On a clean `main`, `scripts/release.sh <version>` updates `galaxy.yml`, `pyproject.toml`,
`uv.lock`, the `NEBULA_VERSION` example in `README.md`, regenerates `requirements*.txt`, commits
`chore(release): <version>` and tags it. Pushing the tag runs `.github/workflows/release.yml`: it creates a GitHub release
with generated notes, then fails unless the tag is on `main` and matches `galaxy.yml`, publishes to Ansible Galaxy with
the `GALAXY_API_KEY` secret, and attaches the collection archive to the release.
