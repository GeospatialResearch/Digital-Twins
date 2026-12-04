#!/bin/bash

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

# Used by docker to import environment variables into a docker container without baking them into the image.
# Used when runtime environment variables are not enough, for example, when a config file needs to be written.

# In a cloud environment there isn't a port value, this is derived from the use of https (port 443) so there's no need to include the port.
BACKEND_URL=$BACKEND_HOST
if [[ ! -z "$BACKEND_PORT" ]]; then
  BACKEND_URL=$BACKEND_URL:$BACKEND_PORT
fi

export BACKEND_URL

GEOSERVER_URL=$GEOSERVER_HOST
if [[ ! -z "$GEOSERVER_PORT" ]]; then
  GEOSERVER_URL=$GEOSERVER_URL:$GEOSERVER_PORT
fi

export GEOSERVER_URL

# List of variables to substitute
ENV_VARS_TO_FILL='$CESIUM_ACCESS_TOKEN,$LINZ_BASEMAPS_API_KEY,$BACKEND_URL,$GEOSERVER_URL'

# Substitute variables and save whole file to variable, sponge is not available to buffer.
for FILE_TO_SUB in "wwwroot/config.json" "wwwroot/init/catalog.json"
do
  SUBBED=$(envsubst "$ENV_VARS_TO_FILL" < "$FILE_TO_SUB")
  # Overwrite original file.
  echo "$SUBBED" > "$FILE_TO_SUB"
done
# Run original terria startup command
node ./node_modules/terriajs-server/lib/app.js --config-file serverconfig.json
