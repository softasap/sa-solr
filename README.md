sa-solr
=======

[![CI](https://github.com/softasap/sa-solr/actions/workflows/ci.yml/badge.svg)](https://github.com/softasap/sa-solr/actions/workflows/ci.yml)

Installs [Apache Solr](https://solr.apache.org) from the official Apache
tarball. On systemd platforms the role uses the bundled
`bin/install_solr_service.sh` wizard from the distribution archive (the
official install path); on OpenRC platforms (alpine) the role mirrors the
wizard's layout manually and registers an OpenRC init script. Downloads are
verified against the published `.sha512` sidecar on
`downloads.apache.org`.

Currently installs **Solr 10.1.0** (current stable line, verified
2026-12-30) on a **Java 21** runtime. Solr 10 enforces the Java 21 floor
itself (`bin/solr` refuses older JVMs); java is installed from the distro
repositories (no pinned JDK downloads). The role previously installed
Solr 8.5.2 with Java 8 — both are long-EOL, see *Migration notes* below.

Usage:

Simple:

```

  roles:
     - {
         role: "sa-solr",
         option_install_java: true
       }


```

Full:

```

  roles:
     - {
         role: "sa-solr",
         option_install_java: true,
         solr_version: "10.1.0",

         solr_files_path: /var/solr,
         solr_install_path: /opt,
         solr_port: 8983,
         solr_service: solr,
         solr_user: solr

       }


```


see box-example for standalone deployment demo


Upon deploy SOLR will be available at http://TARGETHOST:8983/solr/#/

Install layout (produced by the official wizard, identical on all platforms):

- `/opt/solr-<version>/` — installation tree, `/opt/solr` symlink
- `/var/solr` — live/writable tree: `data/` (indexes, one dir per core),
  `logs/`, `log4j2.xml`
- `/etc/default/solr.in.sh` — service configuration (pid dir, data dir,
  logs dir, port). Note: since Solr 9.8 the port variable is named
  `SOLR_PORT_LISTEN` (was `SOLR_PORT`).
- `/etc/systemd/system/solr.service` (systemd) or `/etc/init.d/solr` +
  `/etc/conf.d/solr` (OpenRC/alpine)

Parameters:

- `option_install_java` — install the distro java package (default
  `false`; set `true` if the box has no Java 21 yet)
- `solr_version` — Apache Solr release to install (default `10.1.0`);
  any published version installs the same way
- `solr_download_base_url` — release mirror
  (default `https://downloads.apache.org/solr/solr`; use
  `https://archive.apache.org/dist/solr/solr` for archived versions)
- `solr_files_path` — data/logs/pid dir (default `/var/solr`)
- `solr_install_path` — installation parent dir (default `/opt`)
- `solr_port` — HTTP port (default `8983`)
- `solr_service` — service name (default `solr`)
- `solr_user` — service user, created if missing (default `solr`)
- `solr_java_package` — distro java package override; default resolves
  per family: `openjdk-21-jdk` (Debian/Ubuntu/Suse), `java-21-openjdk`
  (RHEL-family), `openjdk21-jre` (alpine)
- `solr_download_dir` — scratch dir for the tgz + wizard script
  (default `/tmp/solr`)

Checksum verification: the `.sha512` sidecar published next to the tarball
is fetched first and the tarball download is verified against it
(`get_url checksum`). GPG verification against the project
[KEYS](https://downloads.apache.org/solr/KEYS) stays a documented manual
step for environments that require PGP provenance.

SELinux (RHEL-family, enforcing): the role installs
`policycoreutils-python-utils` and labels `/opt/solr` as `bin_t` and
`/var/solr` as `var_lib_t` (synchronously, before the first service start)
so the JVM can execute from the install tree and write to the data tree on
enforcing hosts.

Alpine notes: the official install wizard requires systemd (`systemctl`)
and aborts on unknown distros, so the role performs the wizard's steps
manually and registers `/etc/init.d/solr` (openrc-run) + `/etc/conf.d/solr`
(heap overrides via `SOLR_HEAP`, default `512m`). `bin/solr` is a bash
script, so bash and `openjdk21-jre` (explicit package, not the virtual
java name) are installed.

Migration notes (boilerplate upgrade 2026-12-30):

- solr `8.5.2` (2020, EOL — everything below 9.11 is EOL) → `10.1.0`
  (current stable)
- java `8` (or distro map with openjdk-7/8) → distro-tracked OpenJDK 21
  family map (Solr 10 server floor)
- download URL moved from the dead
  `http://www.apache.org/dist/lucene/solr/...` to
  `https://downloads.apache.org/solr/solr/...`, now sha512-verified
  (legacy flow had no checksum verification)
- dropped dead oracle-java leftovers (see git history):
  `templates/java/get_java.py.j2`, `known_hashes`,
  `alternative_java_6_7_mirror`, `java_debian_install_method`,
  `java_download_folder`, `java_folder`, `java_alias`,
  `option_validate_checksum`, `option_accept_non_oracle_mirror`,
  `java_version`
- dropped legacy scaffolding: `.travis.yml` + 19 `tests/Dockerfile.*`
  + `tests/setup*`/`initctl_faker`/`inventory` (replaced by GitHub
  Actions CI + molecule docker scenario), `Pipfile`/`Pipfile.lock`
  (replaced by Poetry env), prudentia box-example flow + dead
  `.projmodules`/`init.sh` submodule initializer (replaced by
  `init_galaxy.sh` + `requirements.yml` + env-driven `provision_box.sh`)

Testing:

```
poetry install
MOLECULE_TEST_ROLE=sa-solr poetry run molecule test -s default   # libvirt: ubuntu2404, debian13, rocky9, alpine319
MOLECULE_TEST_ROLE=sa-solr poetry run molecule test -s docker    # geerlingguy ubuntu2404 + ubuntu2604
```

The verifier runs a full search round-trip (core admin API create, update
API index, select API query against a control-side expected payload) and a
service-restart survival check proving the `/var/solr` data-dir wiring.

## Migration notes

### From 1.6.0

If you migrate from 1.6.0, grep your playbooks for the variables below — setting any of them now has no effect.

- `option_validate_checksum`, `option_accept_non_oracle_mirror` — removed. Never read by any task, so setting them had no effect.
