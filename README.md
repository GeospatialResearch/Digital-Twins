Copyright © 2021-2026 Geospatial Research Institute Toi Hangarau

# Environmental Digital Data Intelligence Engine (EDDIE)

![image](https://raw.githubusercontent.com/GeospatialResearch/eddie_floodresilience/refs/heads/main/paper/Capture2024.PNG)

A core software framework for creating analytical digital twins with automated environmental/geospatial data gathering,
caching, updating, and processing.
Modular plugins are developed to allow for complex models to be run on-demand, with all input data fetched
automatically. This project started as the Flood Resilience Digital Twin (FReDT), which has now been split off into
[its own project](http://github.com/GeospatialResearch/eddie_floodresilience) while this contains the framework that
FReDT is built upon.

### EDDIE modules

The following digital twins are built as EDDIE plugin modules:

| Module | Description | Repository | EDDIE version |
|---|---|---|---|
| [Flood Resilience Digital Twin](https://fredt.geospatial.ac.nz) (FReDT) | On-demand flood modelling | [eddie_floodresilience](https://github.com/GeospatialResearch/eddie_floodresilience) | v5.0.0 |
| FReDT Smart Ideas | Catchment-scale hydrological and flood scenarios built on FReDT | [FReDT-Smart-Ideas](https://github.com/GeospatialResearch/FReDT-Smart-Ideas) | v5.0.0 |
| EDDIE Antarctica | Polar environmental data in EPSG:3031 | [eddie_antarctica](https://github.com/GeospatialResearch/eddie_antarctica) | v5.0.0 |
| [Ōtākaro Digital Twin](https://geospatial.ac.nz/research/projects/otakaro-digital-twin/) | Pollutant runoff modelling (MEDUSA 2.0) | [eddie_otakaro](https://github.com/GeospatialResearch/eddie_otakaro) | v5.0.0 |

### Related applications

These earlier applications were built with EDDIE components but are not EDDIE modules:

- [Te Awarua Kai Ora](https://teawaruakaiora.co.nz)
- [Carbon Neutral Neighbourhoods Dashboard](carbon-neutral.app.geospatial.ac.nz)

You can find a template repository for creating new applications and plugins [in the EDDIE Template repository](https://github.com/GeospatialResearch/eddie_template).


## Basic running instructions

To use the library you must install it and use it as a framework within an application.
Currently the best way to do this is by pip installing this github repository. 
A template repository for creating new applications and plugins can be found [in the EDDIE Template repository](https://github.com/GeospatialResearch/eddie_template).
Examples of using the library are best found within the [FReDT repository](https://github.com/GeospatialResearch/eddie_floodresilience).

### Writing a plugin

A plugin is a pip-installed package named `eddie_<name>` that declares itself in its `pyproject.toml`:

```toml
[project.entry-points."eddie.plugins"]
otakaro = "eddie_otakaro"
```

EDDIE owns the Flask app, the Celery app and `/wps`. Plugins add optional contributions such as `blueprint`, `tasks`,
`processes` and `catalog()`. See
[Writing a plugin](https://github.com/GeospatialResearch/Digital-Twins/wiki/Writing-a-plugin) on the wiki for the full
contract.

A twin reuses the core's `docker-compose.yml` instead of copying it. With the core as a `lib/eddie` submodule, the
twin's `docker-compose.yml` includes it and overrides only what the twin builds itself:

```yaml
include:
  - lib/eddie/docker-compose.yml

services:
  backend:
    build: { context: ., dockerfile: docker/eddie.Dockerfile }
    # The core's env_file paths point into lib/eddie; !override replaces them with this twin's files
    env_file: !override [ .env, api_keys.env, .env.docker-override ]
  celery_worker:
    build: { context: ., dockerfile: docker/eddie.Dockerfile }
    env_file: !override [ .env, api_keys.env, .env.docker-override ]
  terria_map:
    build: { context: terriajs }
```

### Running the twin

`docker compose up -d` starts the production layout. Only the `ingress` service publishes a port (`WWW_PORT`), and it
serves the whole twin from one web address: `/` is Terria, `/api/` the backend (WPS at `/api/wps`), `/geoserver/`
GeoServer. Set `EDDIE_PUBLIC_URL` in `.env` to the address people use, e.g. `http://localhost:3001` locally. GeoServer's
admin UI and REST API are not served by the ingress. Postgres and Redis are on an internal network that only the
backend, the worker and GeoServer join.

For development, `docker compose -f docker-compose.yml -f docker-compose-dev.yml up -d` also publishes Postgres, the
backend, the worker, GeoServer (including its admin UI) and Redis on `127.0.0.1` only.

The ingress speaks plain HTTP. For HTTPS, either:
- put a TLS-terminating load balancer or reverse proxy in front that forwards to `WWW_PORT` and sets
  `X-Forwarded-Proto`. Publish the ingress on `127.0.0.1:${WWW_PORT}:80` (or not at all) so plain HTTP can't go
  round it. On a host whose shared reverse proxy runs on its own Docker network, join only the `ingress` service to
  that network and drop its `ports`; or
- terminate TLS at the ingress: mount a certificate and key into the `ingress` service, publish port 443, and add a
  `listen 443 ssl` server to a copy of `docker/ingress.conf`.

Either way, set `EDDIE_PUBLIC_URL` to the `https://` address. See also
[Running a twin on a public web address](https://github.com/GeospatialResearch/Digital-Twins/wiki/Writing-a-plugin#running-a-twin-on-a-public-web-address).

### Unsupported Operating Systems

We unfortunately do not support MacOS. Please see [#358](/../../issues/358) for updates or to contribute.

## Contributing

If you are interested in contributing to this project, please see [our contributing page here](CONTRIBUTING.md).

## Support

If you run into an issue, bug, or need help with the software, please consider opening an issue or discussion, this will
be the best way to reach us.

## Setup for EDDIE project software developers

[Visit our wiki](https://github.com/GeospatialResearch/Digital-Twins/wiki/) for some instructions on how to set up your
development machine to work on EDDIE.
