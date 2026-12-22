<div align="center">
  <a href="https://libredevops.org">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://libredevops.org/assets/libre-devops-white.png">
      <img alt="Libre DevOps" src="https://libredevops.org/assets/libre-devops-black.png" width="300">
    </picture>
  </a>
</div>

# Ansible Role: Vagrant box (Linux)

Turns a Linux system into the disk of a Vagrant box, for Hyper-V and libvirt. It changes only what Vagrant needs, so a hardened image stays hardened everywhere else.

[![CI](https://github.com/libre-devops/ansible-role-vagrant-box-linux/actions/workflows/ci.yml/badge.svg)](https://github.com/libre-devops/ansible-role-vagrant-box-linux/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/libre-devops/ansible-role-vagrant-box-linux?sort=semver&label=release)](https://github.com/libre-devops/ansible-role-vagrant-box-linux/releases/latest)
[![Galaxy](https://img.shields.io/badge/galaxy-libre__devops.vagrant__box__linux-EE0000?logo=ansible&logoColor=white)](https://galaxy.ansible.com/ui/standalone/roles/libre_devops/vagrant_box_linux/documentation/)
[![Licence](https://img.shields.io/github/license/libre-devops/ansible-role-vagrant-box-linux)](./LICENSE)

---

## What it does

| Step | What it does |
|---|---|
| Disk | Grows the last partition, its LVM physical volume and the volumes you list, when the box's disk is bigger than the image's. |
| Packages | Installs rsync and Hyper-V's guest services, which tell Hyper-V the VM's address. |
| Hyper-V | Puts Hyper-V's drivers in the initramfs on Red Hat's family, which leaves them out of one made on another hypervisor. Leaves the guest services to udev on Debian and Ubuntu, so they do not hold a boot up for 90 seconds on another hypervisor. Removes LVM's record of the build VM's disk. |
| Account | Makes the `vagrant` user, with Vagrant's two well-known public keys and `sudo` that asks for no password. Its password works on the console and not over SSH. |
| `/tmp` | Changes `noexec` to `exec`, because Vagrant's shell provisioner runs its script from there. |
| First boot | Gives cloud-init its data, so each VM makes its own SSH host keys and machine ID whatever the hypervisor gives it. |

It does not generalise the system or pack the box. [vagrant-boxes](https://github.com/libre-devops/vagrant-boxes) uses it with Packer to do both, on golden images from [packer-images](https://github.com/libre-devops/packer-images).

## Contents

- [Requirements](#requirements)
- [Supported platforms](#supported-platforms)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Role variables](#role-variables)
- [Security](#security)
- [Testing](#testing)
- [Developing](#developing)
- [Releasing](#releasing)

## Requirements

| What | Detail |
|---|---|
| Control node | `ansible-core` 2.16 or later. |
| Collections | `ansible.posix`, and `community.general` when you set `vagrant_box_linux_volumes`. |
| The system | An SSH server that reads `/etc/ssh/sshd_config.d`, `sudo`, and `become: true`. |
| Growing volumes | One LVM physical volume, in the disk's last partition. |

## Supported platforms

| Platform | Tested |
|---|---|
| RHEL 9 and compatible distributions | Molecule on AlmaLinux 9, and as a box on Hyper-V and QEMU |
| Ubuntu 24.04 | Molecule, and as a box on Hyper-V and QEMU |
| Debian 12 | Molecule |

## Installation

```bash
ansible-galaxy role install libre_devops.vagrant_box_linux
ansible-galaxy collection install ansible.posix community.general
```

To install from GitHub pinned to a release tag, use [`examples/requirements.yml`](./examples/requirements.yml). To use the role without Galaxy, see [`docs/using-without-galaxy.md`](./docs/using-without-galaxy.md).

## Quick start

```yaml
- name: Make a Vagrant box
  hosts: all
  become: true
  roles:
    - role: libre_devops.vagrant_box_linux
      vars:
        vagrant_box_linux_hostname: almalinux-9
        vagrant_box_linux_volumes:
          home: 20g
          var: 16g
        vagrant_box_linux_record:
          BOX: example/almalinux-9
          VERSION: 1.0.0
```

With Packer, run it as an [Ansible provisioner](https://developer.hashicorp.com/packer/integrations/hashicorp/ansible) before the step that generalises the image.

## Role variables

| Variable | Default | Purpose |
|---|---|---|
| `vagrant_box_linux_user` | `vagrant` | The account Vagrant signs in with. The role makes it, with sudo that asks for no password. |
| `vagrant_box_linux_password` | `vagrant` | Its password. |
| `vagrant_box_linux_authorized_keys` | Vagrant's two well-known keys | The public keys it accepts, one to a line. Any others it has are removed. |
| `vagrant_box_linux_ssh_password` | `false` | Let it sign in over SSH with its password. By default the password works on the console only. |
| `vagrant_box_linux_packages` | `[rsync]` | Packages every box gets. rsync is for Vagrant's rsync synced folders. |
| `vagrant_box_linux_hyperv` | `true` | Make the box start on Hyper-V too, with its guest services and its drivers in the initramfs. |
| `vagrant_box_linux_hyperv_packages` | `[]` | The guest services' packages. Empty means the distribution's own. |
| `vagrant_box_linux_exec_tmp` | `true` | Let programs run from `/tmp`, where Vagrant's shell provisioner puts its script. |
| `vagrant_box_linux_volumes` | `{}` | LVM volumes to grow, name to size. The last partition grows to the end of the disk first. |
| `vagrant_box_linux_cloud_init` | `true` | Give cloud-init its data, so each VM is set up on its first boot whatever the hypervisor gives it. |
| `vagrant_box_linux_hostname` | `vagrant` | The name a VM has until its Vagrantfile gives it another. |
| `vagrant_box_linux_record` | `{}` | What the box is, written to `/etc/vagrant-box` as `KEY=value` lines. Empty writes none. |

## Security

A Vagrant box has a published user name, password and SSH keys, because that is how Vagrant signs in to one it has never seen. `vagrant up` replaces the key on first use and leaves the password, which is why the role refuses the password over SSH. Run a box on a private network, and do not use one as a server image.

## Testing

Molecule runs the role in containers and [Testinfra](https://testinfra.readthedocs.io/) checks the result.

| Scenario | What it proves |
|---|---|
| `default` | On an image with `/tmp` mounted `noexec`: the account, keys, `sudo` and SSH settings, the guest services, the initramfs configuration, cloud-init's data and the record. A second run changes nothing. |
| `options` | With each switch turned off, the image keeps its own settings, and your own account and key are used. |

A container has no disk or kernel of its own. Growing volumes, starting with the rebuilt initramfs and signing in with Vagrant are tested on VMs by [vagrant-boxes](https://github.com/libre-devops/vagrant-boxes).

## Developing

You need [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just) and [podman](https://podman.io/). CI runs the same recipes.

| Recipe | What it does |
|---|---|
| `just deps` | Installs the pinned Python tools (`uv.lock`) and the collections into `.ansible/`. |
| `just lint` | `yamllint`, `ansible-lint` on the production profile, `ruff` and `zizmor`. |
| `just test [scenario] [platform]` | A Molecule scenario: `default` or `options`. `just test default rhel9`. |
| `just converge <scenario> <platform>` | Runs a scenario and leaves the container. `just login` opens a shell in it. |

## Releasing

1. Move the Unreleased entries in [`CHANGELOG.md`](./CHANGELOG.md) under the new version.
2. Run `just release 1.2.3`. It tags the commit and pushes the tag.
3. The Release workflow creates the GitHub release, imports the tag into Galaxy and installs it back from Galaxy to check. It needs the `GALAXY_API_KEY` secret from the libre-devops organisation.

## Licence

[MIT](./LICENSE).
