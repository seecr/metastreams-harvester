# Metastreams Harvester

Gathers metadata from OAI-PMH repositories, maps it, and delivers it to an index or
the file system: a harvester with a web control panel, for people who look after many
repositories. The successor of
[Meresco Harvester](https://github.com/seecr/meresco-harvester).

- **Harvest** with OAI-PMH, incremental, on a schedule: per repository the times it
  may harvest (time slots), and a full refresh when needed.
- **Map** each record with a mapping, a piece of Python per repository that checks and
  changes the record before it goes on.
- **Deliver** to a Meresco index with SRU update, to the file system, or to several
  targets at once.
- **Manage** domains, repositories, repository groups, mappings and targets in the
  control panel, with users and groups and passwords stored with Argon2.
- **Watch** the status of every repository, with errors and RSS feeds, and send
  measurements to [Gustos](https://seecr.nl/en/projects/gustos), Seecr's monitoring.
- **Automate** with the API: `metastreams-harvester-api` sets repositories to refresh
  from a script, with an API key.

Built on [Meresco](https://github.com/seecr/meresco-components), the open-source
platform for search engines, repositories and archives that [Seecr](https://seecr.nl)
develops since 2007. Maintained, and in production every day.

## What's in it

- `meresco-harvester-server`: the control panel, the API and the harvester's internal
  server. An example configuration is in `examples/`.
- `meresco-harvester`: does the harvesting, for one domain.
- `metastreams-harvester-api`: the API from the command line.
- `metastreams-harvester-clone-domain`: copy a domain.
- `metastreams-password-tool`: check or change a user's password.

## Installing

With Seecr's Debian packages (`python3-metastreams-harvester`), available by
subscription. [Get in touch](https://seecr.nl/en/contact).

From source: the dependencies are in `deps.txt`. Run the tests with:

```sh
cd test
./alltests.sh
```

## License

GPL-2.0, see [COPYING](COPYING).
