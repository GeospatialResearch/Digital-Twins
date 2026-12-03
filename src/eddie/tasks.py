# Copyright © 2021-2026 Geospatial Research Institute Toi Hangarau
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

"""
Runs backend tasks using Celery. Allowing for multiple long-running tasks to complete in the background.
Allows the frontend to send tasks and retrieve status later.
"""
import logging
import pathlib
import traceback
import urllib.parse
from typing import Dict, Optional, Tuple

import billiard.einfo
from celery import Celery, states
import geopandas as gpd
import shapely
import sqlalchemy.exc

from eddie.config import EnvVariable
from eddie.digitaltwin import retrieve_from_instructions
from eddie.digitaltwin.utils import retry_function, setup_logging
from eddie.discover_plugins import discover_plugins, plugin_contribution
from eddie.digitaltwin.working_crs import to_working_crs_rectangle


def broker_url(host: str, port: str, password: Optional[str]) -> str:
    """
    Build the Redis URL that Celery uses as both message broker and result backend.

    Parameters
    ----------
    host : str
        Redis host name.
    port : str
        Redis port.
    password : Optional[str]
        Redis password (redis-server --requirepass). Empty or None connects without one.

    Returns
    -------
    str
        The Redis URL, with the password percent-encoded so any character is safe.
    """
    auth = f":{urllib.parse.quote(password, safe='')}@" if password else ""
    return f"redis://{auth}{host}:{port}/0"


# Setup celery backend task management
message_broker_url = broker_url(
    EnvVariable.MESSAGE_BROKER_HOST, EnvVariable.MESSAGE_BROKER_PORT, EnvVariable.MESSAGE_BROKER_PASSWORD
)
app = Celery("tasks", backend=message_broker_url, broker=message_broker_url)

setup_logging()
log = logging.getLogger(__name__)


class OnFailureStateTask(app.Task):
    """Task that switches state to FAILURE if an exception occurs."""  # pylint: disable=too-few-public-methods

    # noinspection PyIncorrectDocstring
    def on_failure(self,
                   exc: Exception,
                   _task_id: str,
                   _args: Tuple,
                   _kwargs: Dict,
                   _einfo: billiard.einfo.ExceptionInfo) -> None:
        """
        Change state to FAILURE and add exception to task data if an exception occurs.

        Parameters
        ----------
        exc : Exception
            The exception raised by the task.
        """
        self.update_state(state=states.FAILURE, meta={
            "exc_type": type(exc).__name__,
            "exc_message": traceback.format_exc().split('\n'),
            "extra": None
        })


@app.task(base=OnFailureStateTask)
def add_base_data_to_db(selected_polygon_wkt: str, instruction_json_path: pathlib.Path | str | None = None) -> None:
    """
    Task to ensure static base data for the given area is added to the database.

    Parameters
    ----------
    selected_polygon_wkt : str
        The polygon defining the selected area to add base data for. Defined in WKT form.
    instruction_json_path : pathlib.Path | str | None
        The path to the instruction json file that specifies the geospatial data to be retrieved.
        Can be a string to allow crossing over interfaces that only allow more primitive types.
        If this is None, then no new data will be downloaded from the internet but meta tables and geoserver will still
        be initialised.
    """
    selected_polygon = wkt_to_gdf(selected_polygon_wkt)
    # Set up retry/timeout controls
    retries = 3
    delay_seconds = 30
    # Try to initialise db, with a retry set up in case of database exceptions that happen when concurrent access occurs
    retry_function(retrieve_from_instructions.main,
                   retries,
                   delay_seconds,
                   sqlalchemy.exc.IntegrityError,
                   selected_polygon,
                   instruction_json_path)


def wkt_to_gdf(wkt: str) -> gpd.GeoDataFrame:
    """
    Transform a WKT string polygon into a GeoDataFrame.

    Parameters
    ----------
    wkt : str
        The WKT form of the polygon to be transformed. In WGS84 CRS (epsg:4326).

    Returns
    -------
    gpd.GeoDataFrame
        The GeoDataFrame form of the polygon after being transformed, as a rectangle in the working CRS.
    """
    selected_polygon = gpd.GeoDataFrame(index=[0], crs="epsg:4326", geometry=[shapely.from_wkt(wkt)])

    # Convert the polygon to the working crs, and recalculate the bounds to ensure it is a rectangle.
    return to_working_crs_rectangle(selected_polygon)


# Plugins must be imported after app to remove a circular dependency
eddie_plugins = discover_plugins()
for plugin in eddie_plugins.values():
    plugin_contribution(plugin, "tasks")  # Importing the plugin's tasks registers them with this Celery app
