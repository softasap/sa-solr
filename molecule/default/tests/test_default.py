import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_solr_layout(host):
    assert host.file('/opt/solr/bin/solr').exists
    assert host.file('/var/solr/data').is_directory
    assert host.file('/var/solr/logs').is_directory


def test_solr_port_listening(host):
    assert host.socket(f'tcp://0.0.0.0:8983').is_listening
