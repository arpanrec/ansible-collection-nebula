# Ansible Role: Shfmt (arpanrec.nebula.shfmt)

## Shfmt and ShellCheck

The role installs two shell script tools for the current user:

- [shfmt](https://github.com/mvdan/sh) formats shell scripts for POSIX shell, Bash and mksh. The role downloads the
  Linux release binary for the host architecture (`x86_64` or `aarch64`), keeps it in the download cache directory,
  and copies it to its install path.
- [ShellCheck](https://github.com/koalaman/shellcheck) finds bugs and risky constructs in shell scripts. The role
  downloads the Linux release `.tar.xz` for the host architecture (`x86_64` or `aarch64`), keeps it in the same
  download cache directory, and copies the `shellcheck` binary from it to its install path.

Neither release publishes a checksum file, so the downloads are not verified against one. The host needs `tar` and
`xz` to unpack ShellCheck. The role fails when run as `root`.

## Variable

| Variable                                  | Type  | Required | Default                                              | Example  | Description                                                                                                                                                                                         |
| ----------------------------------------- | ----- | -------- | ---------------------------------------------------- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `shfmt_rv_executable_bin_path`            | `str` | `false`  | `{{ ansible_facts.user_dir }}/.local/bin/shfmt`      | -        | Install path for shfmt.                                                                                                                                                                             |
| `shfmt_rv_version`                        | `str` | `false`  | `fetch_latest_version`                               | `3.15.0` | shfmt release version, without the `v` prefix. If set to `fetch_latest_version`, it fetches the latest stable release from [GitHub releases](https://github.com/mvdan/sh/releases).                 |
| `shfmt_rv_shellcheck_executable_bin_path` | `str` | `false`  | `{{ ansible_facts.user_dir }}/.local/bin/shellcheck` | -        | Install path for ShellCheck.                                                                                                                                                                        |
| `shfmt_rv_shellcheck_version`             | `str` | `false`  | `fetch_latest_version`                               | `0.12.0` | ShellCheck release version, without the `v` prefix. If set to `fetch_latest_version`, it fetches the latest stable release from [GitHub releases](https://github.com/koalaman/shellcheck/releases). |
| `shfmt_rv_tmp_download_dir`               | `str` | `false`  | `{{ ansible_facts.user_dir }}/.cache/nebula/shfmt`   | -        | Directory that keeps the downloaded shfmt binary and ShellCheck archive.                                                                                                                            |

### Example Playbook Shfmt

```yaml
- name: Include Shfmt
  ansible.builtin.import_role:
      name: arpanrec.nebula.shfmt
```

### Testing Shfmt

```bash
molecule test -s role.shfmt.docker
```
