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

# Entrypoint for running a Celery worker

# Activate python virtual environment
source /venv/bin/activate

# Run health-checker application, which reports back on the health of this container.
# And in parallel run the celery workers
health-checker --listener 0.0.0.0:5001 --log-level error --script-timeout 10 --script "celery -A src.tasks inspect ping"  \
& celery -A src.tasks worker -P threads --loglevel=INFO
