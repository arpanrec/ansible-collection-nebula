---
name: add-cli-tools
description: 'Workflow for adding a new CLI tool, such as pnpm or betterleaks, to the ansible-collection-nebula collection. Covers deciding how the tool is distributed and which existing role to copy, adding the tool to the version_db lookup (a module in plugins/module_utils/version_db, the SupportedApps enum, the dispatch in __init__.py and the lookup documentation), writing the role (defaults, vars, prerequisites, download with checksum, install, link), the Docker molecule scenario and its verify, the GitHub workflow, the role README, the root README and the server_workspace playbook and its docs, plus the checks to run and the commit message. Load before creating, renaming or extending a tool role.'
metadata:
    version: '0.1.12'
---

# add-cli-tools

A tool role installs one CLI into the current user's home from a GitHub release. Every tool touches the same set of
files, so work through the steps in order and finish all of them in one change.

## 1. Look at the release first

Open the tool's latest release page or call `https://api.github.com/repos/<owner>/<repo>/releases` and note:

- the tag format (`v1.2.3`, `bun-v1.2.3`, plain `1.2.3`), and whether the repository also publishes tags for other
  packages (pnpm's repository has `pnpr@...` tags); the tag prefix keeps those out,
- the Linux asset names for x86_64 and aarch64 and how the architecture is spelled (`x64`, `amd64`, `arm64`, `aarch64`),
- the archive type (`.tar.gz` needs `tar`, `.zip` needs `unzip`) and what it holds. Download one and list it: a single
  binary, a binary inside a folder, or a binary with sibling files it needs at run time,
- whether the release publishes a checksum file (`checksums.txt`, `SHASUMS256.txt`). If it publishes none, the role
  downloads without a checksum and its README says so.
- whether the binary still works through a symlink. Run it through one before choosing the layout.

Then copy the closest existing role instead of starting from nothing:

| Release shape                                         | Copy          |
| ----------------------------------------------------- | ------------- |
| `.tar.gz` with one binary and a `checksums.txt`       | `betterleaks` |
| `.zip` with a folder holding the binary plus an alias | `bun`         |
| `.tar.gz` with a binary and files it needs next to it | `pnpm`        |
| `.tar.gz` of a whole runtime that other tools run on  | `nodejs`      |

## 2. Add the tool to the version lookup

1. Create `plugins/module_utils/version_db/<tool>.py` from `betterleaks.py` or `bun.py`. Set the repository, the tag
   prefix, the architecture map and the download link. Read the version from the `<tool>_rv_version` keyword. Set
   `_checksum` to `sha256:<checksums file URL>` when the release has one, and `_extras` for anything the role needs
   to know, such as the folder name inside the archive. Keep the module docstring in the same shape as the others.
2. Add `<TOOL> = "<tool>"` to `SupportedApps` in `models.py` and a line for it in the docstring list above the enum.
3. Add a `case SupportedApps.<TOOL>.value:` branch to `get_version` in `plugins/module_utils/version_db/__init__.py`
   with a local import, like the other branches.
4. Add the tool to the list of supported names in the `description` of `plugins/lookup/version_db.py`.

`github_release_tag_search` already skips GitHub pre-releases and tags with a pre-release suffix, and it skips tags that
do not start with the prefix. The python files must pass black, isort, mypy (strict), pylint and pyright, and import
sibling modules with relative imports.

## 3. Write the role

Create `roles/<tool>/` with `defaults/main.yml`, `vars/main.yml`, `meta/main.yml`, `tasks/main.yml`,
`tasks/prerequisites.yml` and `README.md`.

- `defaults/main.yml`: `<tool>_rv_executable_bin_path` (default `~/.local/bin/<tool>`), `<tool>_rv_tmp_download_dir`
  (default `~/.cache/nebula/<tool>`) and `<tool>_rv_version` (default `fetch_latest_version`). Add `<tool>_rv_install_path`
  when the tool needs a directory of its own.
- `vars/main.yml`: the internal path of the downloaded archive, named with a leading double underscore and built from
  the resolved version so a new version downloads again.
- `meta/main.yml`: namespace `arpanrec`, author, a one-line description, license `MIT`, `min_ansible_version: "2.10"`.
- `tasks/prerequisites.yml`: fail if the user is `root`, check that `tar` or `unzip` exists, gather facts.
- `tasks/main.yml`: import the prerequisites, create the bin directory, resolve the release through the lookup,
  `stat` the cached archive, download it in a `block` with a `rescue` that deletes the partial file and fails, then
  unpack and install. Unpack into a temporary directory and copy the binary when only the binary is needed, or unpack
  into the install path and link the binary when the release ships files next to it.

Rules that make the second converge report no change:

- The download is skipped when the cached archive exists, and the install steps either copy with `copy` (which reports
  a change only when the content differs) or run only when the installed version differs from the resolved one.
- Anything that always runs, such as a temporary directory or a version check, sets `changed_when: false`.
- Task names, FQCNs and named arguments follow the conventions in the project guide.

## 4. Add the molecule scenario

Copy `molecule/role.betterleaks.docker/` to `molecule/role.<tool>.docker/` and replace the names. In
`Dockerfile.j2` install `tar` or `unzip` to match the archive, and anything the tool needs to run. In `verify.yml`
resolve the version with the lookup, run `<tool> --version` with the install directory on `PATH`, and assert that the
reported version equals the resolved one. Adjust the assertion when the tool prints more than the version.

## 5. Add the workflow

Copy `.github/workflows/molecule_test_role_betterleaks.yml` to `molecule_test_role_<tool>.yml`, replace the names, and
point the `paths` filter at the new files: the workflow, `molecule/role.<tool>.docker/**`, `roles/<tool>/**`,
`plugins/module_utils/version_db/<tool>.py` and the shared lookup files already listed. Keep the pinned action versions
as they are.

## 6. Document it

- `roles/<tool>/README.md`: what the role installs and from where, the supported architectures, the checksum situation,
  a variable table (name, type, required, default, example, description) and the molecule test command. Describe values,
  never internal variable names.
- Root `README.md`: add `- [Name (<tool>)](/roles/<tool>/README.md)` to the role list.
- `playbooks/server_workspace.md`: add `- [Name](../roles/<tool>/README.md) -> <tool>` to the enabled-by-default list.
- `playbooks/server_workspace.yml`: add an `include_role` task named
  `Server Workspace | Include Role | User Apps | <Name>` with the `<tool>` tag, applied to the role as well, after the
  last tool.

## 7. Check and report

Run `ansible-lint`, `yamllint .`, the Python checks for the files you touched, Prettier on the Markdown, YAML and JSON
files you changed, and `molecule test -s role.<tool>.docker`. If Docker is not available, say that the scenario was
not run. Do not edit `CHANGELOG.md`, `galaxy.yml` or `pyproject.toml` versions; they change only when a release is prepared.

Suggest the commit message `feat(<tool>): add <tool> role`, with a body that lists the lookup entry, the role, the
molecule scenario, the workflow and the docs. Do not run git unless the user asks.
