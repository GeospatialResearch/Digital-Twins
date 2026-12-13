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

`docker compose up -d` starts the production layout: one ingress on `WWW_PORT` serves Terria at `/`, the backend at
`/api/` and GeoServer at `/geoserver/`. Set `EDDIE_PUBLIC_URL` in `.env` to that address. For development, run
`docker compose -f docker-compose.yml -f docker-compose-dev.yml up -d`, which also publishes each service on
`127.0.0.1`. See
[Deploying a twin](https://github.com/GeospatialResearch/Digital-Twins/wiki/Deploying-a-twin) on the wiki for HTTPS,
shared hosts and reusing this compose file from a twin.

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
