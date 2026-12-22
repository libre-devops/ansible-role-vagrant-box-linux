# Security policy

## Reporting a vulnerability

Report vulnerabilities in this role privately, through [GitHub's private vulnerability reporting](https://github.com/libre-devops/ansible-role-vagrant-box-linux/security/advisories/new). Do not open a public issue.

## What the role does to a system

| Step | Effect |
|---|---|
| Account | Adds a `vagrant` user with a published password, two published SSH keys and `sudo` without a password. |
| SSH | Refuses that password over SSH unless `vagrant_box_linux_ssh_password` is `true`. Other accounts keep the server's settings. |
| `/tmp` | Removes `noexec`, unless `vagrant_box_linux_exec_tmp` is `false`. |
| Packages | Installs from the system's own repositories. |

Anyone who can reach a box's SSH port before its first `vagrant up` finishes can sign in with the published key. Run boxes on a private network.
