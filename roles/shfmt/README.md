# Ansible Role: Shfmt (arpanrec.nebula.shfmt)

## Shfmt

[shfmt](https://github.com/mvdan/sh) formats shell scripts for POSIX shell, Bash and mksh. The role downloads the
Linux release binary for the host architecture (`x86_64` or `aarch64`), keeps it in the download cache directory, and
copies it to the install path for the current user. The release publishes no checksum file, so the download is not
verified against one. The role fails when run as `root`.

## Variable

| Variable                       | Type  | Required | Default                                            | Example  | Description                                                                                                                                                                   |
| ------------------------------ | ----- | -------- | -------------------------------------------------- | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `shfmt_rv_executable_bin_path` | `str` | `false`  | `{{ ansible_facts.user_dir }}/.local/bin/shfmt`    | -        | Install path for shfmt.                                                                                                                                                       |
| `shfmt_rv_version`             | `str` | `false`  | `fetch_latest_version`                             | `3.15.0` | Release version, without the `v` prefix. If set to `fetch_latest_version`, it fetches the latest stable release from [GitHub releases](https://github.com/mvdan/sh/releases). |
| `shfmt_rv_tmp_download_dir`    | `str` | `false`  | `{{ ansible_facts.user_dir }}/.cache/nebula/shfmt` | -        | Directory that keeps the downloaded release binary.                                                                                                                           |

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
