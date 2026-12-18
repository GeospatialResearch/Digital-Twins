# syntax=docker/dockerfile:1.4

# Copyright © 2024-2026 Geospatial Research Institute Toi Hangarau
# LICENSE: https://github.com/GeospatialResearch/Digital-Twins/blob/master/LICENSE
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

FROM ghcr.io/terriajs/terriamap:0.4.1

# Install envsubst dependencies
USER root
RUN <<EOF
    apt-get update
    apt-get install -y --no-install-recommends gettext-base
    # Cleanup image and remove junk
    rm -fr /var/lib/apt/lists/*
EOF
USER node

# Copy Terria.js config
COPY --chown=node:node --chmod=644 client_config.json wwwroot/config.json
COPY --chown=node:node --chmod=644 catalog.json wwwroot/init/catalog.json

COPY --chown=root:root --chmod=755 entrypoint.sh .
SHELL ["/bin/bash", "-c"]
ENTRYPOINT ["/app/entrypoint.sh"]
