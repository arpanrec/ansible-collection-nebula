# Ansible Role: Turso (arpanrec.nebula.turso)

## Turso

[Turso CLI](https://github.com/tursodatabase/turso-cli) manages Turso databases, groups and auth tokens from the
command line. The role downloads the Linux release tarball for the host architecture (`x86_64` or `aarch64`), verifies
it against the release's `checksums.txt`, and keeps it in the download cache directory. It then extracts only the
`turso` binary into a temporary directory, copies it to the install path for the current user, and removes the
temporary directory. Shell completions in the tarball are not installed. The role fails when run as `root`.

## Variable

| Variable                       | Type  | Required | Default                                            | Example  | Description                                                                                                                                                                                  |
| ------------------------------ | ----- | -------- | -------------------------------------------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `turso_rv_executable_bin_path` | `str` | `false`  | `{{ ansible_facts.user_dir }}/.local/bin/turso`    | -        | Install path for turso.                                                                                                                                                                      |
| `turso_rv_version`             | `str` | `false`  | `fetch_latest_version`                             | `1.0.34` | Release version, without the `v` prefix. If set to `fetch_latest_version`, it fetches the latest stable release from [GitHub releases](https://github.com/tursodatabase/turso-cli/releases). |
| `turso_rv_tmp_download_dir`    | `str` | `false`  | `{{ ansible_facts.user_dir }}/.cache/nebula/turso` | -        | Directory that keeps the downloaded release tarball.                                                                                                                                         |

### Example Playbook Turso

```yaml
- name: Include Turso
  ansible.builtin.import_role:
      name: arpanrec.nebula.turso
```

### Testing Turso

```bash
molecule test -s role.turso.docker
```
