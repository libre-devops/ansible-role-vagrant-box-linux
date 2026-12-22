"""What the role's defaults leave on an image with a noexec /tmp."""

import os

import pytest
from testinfra.utils.ansible_runner import AnsibleRunner

# Straight to each container: through Ansible, every command would start an Ansible of its own.
testinfra_hosts = [f"podman://{name}" for name in AnsibleRunner(os.environ["MOLECULE_INVENTORY_FILE"]).get_hosts("all")]

GUEST_SERVICES = {"almalinux": "hyperv-daemons", "debian": "hyperv-daemons", "ubuntu": "linux-cloud-tools-generic"}


@pytest.fixture
def root(host):
    with host.sudo():
        yield host


def test_the_account(root):
    user = root.user("vagrant")
    assert user.shell == "/bin/bash"
    assert user.password.startswith("$6$")
    assert user.expiration_date is None
    assert root.check_output("chage --list vagrant | grep '^Password expires'").endswith("never")


def test_both_well_known_keys_and_no_others(root):
    keys = root.file("/home/vagrant/.ssh/authorized_keys")
    assert keys.mode == 0o600
    assert [line.split()[0] for line in keys.content_string.splitlines()] == ["ssh-ed25519", "ssh-rsa"]


def test_sudo_asks_for_no_password(root):
    assert root.check_output("runuser -u vagrant -- sudo -n id -u") == "0"


@pytest.mark.parametrize("setting", ["passwordauthentication no", "kbdinteractiveauthentication no"])
def test_the_password_does_not_work_over_ssh(root, setting):
    assert setting in root.check_output("sshd -T -C user=vagrant,host=localhost,addr=127.0.0.1").splitlines()


def test_other_accounts_keep_the_servers_own_settings(root):
    before = "passwordauthentication yes"
    assert before in root.check_output("sshd -T -C user=root,host=localhost,addr=127.0.0.1").splitlines()


def test_the_guest_services_and_rsync(host):
    assert host.package(GUEST_SERVICES[host.system_info.distribution]).is_installed
    assert host.exists("rsync")


def test_the_guest_services_wait_for_hyperv(host):
    if host.system_info.distribution != "almalinux":
        for service in ("kvp", "vss", "fcopy"):
            assert not host.service(f"hv-{service}-daemon").is_enabled
            assert host.run(f"grep -rh 'SYSTEMD_WANTS.*hv-{service}-daemon.service' /usr/lib/udev/rules.d").rc == 0


def test_the_initramfs_configuration(host):
    config = host.file("/etc/dracut.conf.d/90-hyperv.conf")
    if host.system_info.distribution == "almalinux":
        assert 'add_drivers+=" hv_vmbus hv_storvsc hv_netvsc ' in config.content_string
    else:
        assert not config.exists


def test_the_build_disk_is_forgotten(root):
    assert not root.file("/etc/lvm/devices/system.devices").exists


def test_programs_run_from_tmp_now_and_after_a_restart(host):
    assert "noexec" not in host.check_output("findmnt --noheadings --output OPTIONS --mountpoint /tmp")
    assert host.file("/etc/fstab").contains("^tmpfs /tmp tmpfs defaults,rw,nosuid,nodev,exec,relatime 0 0$")


def test_cloud_init_has_its_data(host):
    data = host.file("/etc/cloud/cloud.cfg.d/90-vagrant.cfg").content_string
    assert 'local-hostname: "molecule"' in data
    assert "datasource_list: [NoCloud, None]" in data


def test_the_record(host):
    assert host.file("/etc/vagrant-box").content_string == "BOX=libre-devops/molecule\nVERSION=1.2.3\n"
