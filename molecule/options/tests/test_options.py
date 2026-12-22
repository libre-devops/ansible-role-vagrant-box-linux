"""Each switch turned off leaves the image as it was."""

import os

import pytest
from testinfra.utils.ansible_runner import AnsibleRunner

# Straight to each container: through Ansible, every command would start an Ansible of its own.
testinfra_hosts = [f"podman://{name}" for name in AnsibleRunner(os.environ["MOLECULE_INVENTORY_FILE"]).get_hosts("all")]


@pytest.fixture
def root(host):
    with host.sudo():
        yield host


def test_the_account_and_key_are_the_ones_given(root):
    assert not root.user("vagrant").exists
    keys = root.file("/home/builder/.ssh/authorized_keys").content_string.splitlines()
    assert len(keys) == 1 and keys[0].endswith("molecule")
    assert root.check_output("runuser -u builder -- sudo -n id -u") == "0"


def test_the_password_works_over_ssh(root):
    settings = root.check_output("sshd -T -C user=builder,host=localhost,addr=127.0.0.1").splitlines()
    assert "passwordauthentication yes" in settings


def test_the_extra_package(host):
    assert host.package("tree").is_installed


def test_tmp_stays_noexec(host):
    assert "noexec" in host.check_output("findmnt --noheadings --output OPTIONS --mountpoint /tmp")


@pytest.mark.parametrize(
    "path", ["/etc/dracut.conf.d/90-hyperv.conf", "/etc/cloud/cloud.cfg.d/90-vagrant.cfg", "/etc/vagrant-box"]
)
def test_nothing_else_is_written(host, path):
    assert not host.file(path).exists


def test_lvm_keeps_its_devices_file(root):
    assert root.file("/etc/lvm/devices/system.devices").exists
