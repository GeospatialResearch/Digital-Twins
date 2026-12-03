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

"""Collection of utils that are used for system and environment configuration."""

import os
import pathlib
from typing import Optional

from dotenv import load_dotenv

cwd = pathlib.Path(os.getcwd())
load_dotenv((cwd / ".env").as_posix())
load_dotenv((cwd / "api_keys.env").as_posix())


def _get_env_variable_func(var_name: str, default: Optional[str] = None, allow_empty: bool = False) -> str:
    """
    Read a string environment variable, with settings to allow defaults, empty values.
    To read a boolean use _get_bool_env_variable.

    For public use please use EnvVariable.
    This module-level function is used by EnvVariable and children, but has been separated to simplify their usage.

    Parameters
    ----------
    var_name : str
        The name of the environment variable to retrieve.
    default : Optional[str] = None
        Default return value if the environment variable is empty or does not exist.
    allow_empty : bool
        If False then a KeyError will be raised if the environment variable is empty.

    Returns
    -------
    str
        The environment variable, or default if it is empty or does not exist.

    Raises
    ------
    KeyError
        If allow_empty is False and the environment variable is empty string or None
    """
    env_var = os.getenv(var_name)
    if default is not None and env_var in (None, ""):
        # Set env_var to default, but do not override empty str with None
        env_var = default
    if not allow_empty and env_var in (None, ""):
        raise KeyError(f"Environment variable {var_name} not set, and allow_empty is False")
    return env_var


def _get_bool_env_variable_func(var_name: str, default: Optional[bool] = None) -> bool:
    """
    Read an environment variable and attempts to cast to bool, with settings to allow defaults.
    For bool casting we have the problem where bool("False") == True
    but this function fixes that so get_bool_env_variable("False") == False

    For public use please use EnvVariable.
    This module-level function is used by EnvVariable and children, but has been separated to simplify their usage.

    Parameters
    ----------
    var_name : str
        The name of the environment variable to retrieve.
    default : Optional[bool] = None
        Default return value if the environment variable does not exist.

    Returns
    -------
    bool
        The environment variable, or default if it does not exist

    Raises
    ------
    ValueError
        If allow_empty is False and the environment variable is empty string or None
    """
    env_variable = _get_env_variable_func(var_name, str(default))
    try:
        return cast_str_to_bool(env_variable)
    except ValueError as e:
        raise ValueError(f"Environment variable {var_name}={env_variable}"
                         f" cannot be cast to bool due to ValueError.") from e


def cast_str_to_bool(string: str) -> bool:
    """
    Attempt to cast a str to bool.
    For bool casting we have the problem where bool("False") == True
    but this function fixes that so cast_str_to_bool("False") == False

    Parameters
    ----------
    string : str
        The string to be cast to bool.

    Returns
    -------
    bool
        The interpreted value of the string.

    Raises
    ------
    ValueError
        If the string cannot be cast to bool.
    """
    truth_values = {"true", "t", "1"}
    false_values = {"false", "f", "0"}
    if string.lower() in truth_values:
        return True
    elif string.lower() in false_values:
        return False
    raise ValueError(f"String {string} being casted to bool but is not in {truth_values} or {false_values}")


class EnvVariable:  # pylint: disable=too-few-public-methods
    """Encapsulates all environment variable fetching, ensuring proper defaults and types."""

    @staticmethod
    def _get_env_variable(var_name: str, default: Optional[str] = None, allow_empty: bool = False) -> str:
        """
        Read a string environment variable, with settings to allow defaults, empty values.
        To read a boolean use _get_bool_env_variable.

        For public use please use EnvVariable.

        Parameters
        ----------
        var_name : str
            The name of the environment variable to retrieve.
        default : Optional[str] = None
            Default return value if the environment variable is empty or does not exist.
        allow_empty : bool
            If False then a KeyError will be raised if the environment variable is empty.

        Returns
        -------
        str
            The environment variable, or default if it is empty or does not exist.

        Raises
        ------
        KeyError
            If allow_empty is False and the environment variable is empty string or None
        """
        return _get_env_variable_func(var_name, default, allow_empty)

    @staticmethod
    def _get_bool_env_variable(var_name: str, default: Optional[bool] = None) -> bool:
        """
        Read an environment variable and attempts to cast to bool, with settings to allow defaults.
        For bool casting we have the problem where bool("False") == True
        but this function fixes that so get_bool_env_variable("False") == False

        For public use please use EnvVariable.

        Parameters
        ----------
        var_name : str
            The name of the environment variable to retrieve.
        default : Optional[bool] = None
            Default return value if the environment variable does not exist.

        Returns
        -------
        bool
            The environment variable, or default if it does not exist

        Raises
        ------
        ValueError
            If allow_empty is False and the environment variable is empty string or None
        """
        return _get_bool_env_variable_func(var_name, default)

    DATA_DIR_GEOSERVER = pathlib.Path(_get_env_variable("DATA_DIR_GEOSERVER"))

    POSTGRES_HOST = _get_env_variable("POSTGRES_HOST", default="localhost")
    POSTGRES_PORT = _get_env_variable("POSTGRES_PORT", default="5431")
    POSTGRES_INTERNAL_HOST = "db_postgres" \
        if _get_env_variable("POSTGRES_HOST", default="localhost") == "localhost" \
        else _get_env_variable("POSTGRES_HOST")
    POSTGRES_INTERNAL_PORT = _get_env_variable("POSTGRES_INTERNAL_PORT", default="5432")
    POSTGRES_DB = _get_env_variable("POSTGRES_DB", default="db")
    POSTGRES_USER = _get_env_variable("POSTGRES_USER", default="postgres")
    POSTGRES_PASSWORD = _get_env_variable("POSTGRES_PASSWORD")

    MESSAGE_BROKER_HOST = _get_env_variable("MESSAGE_BROKER_HOST", default="localhost")
    # Port the backend and workers dial. Inside Docker Compose, Redis listens on 6379.
    MESSAGE_BROKER_PORT = _get_env_variable("MESSAGE_BROKER_PORT", default="6379")
    # Redis password (redis-server --requirepass). Unset: connect without one.
    MESSAGE_BROKER_PASSWORD = _get_env_variable("MESSAGE_BROKER_PASSWORD", allow_empty=True)

    GEOSERVER_HOST = _get_env_variable("GEOSERVER_HOST", default="http://localhost")
    GEOSERVER_PORT = _get_env_variable("GEOSERVER_PORT", default="8088")
    GEOSERVER_INTERNAL_HOST = _get_env_variable("GEOSERVER_INTERNAL_HOST", default=GEOSERVER_HOST)
    GEOSERVER_INTERNAL_PORT = _get_env_variable("GEOSERVER_INTERNAL_PORT", default=GEOSERVER_PORT)
    GEOSERVER_ADMIN_NAME = _get_env_variable("GEOSERVER_ADMIN_NAME", default="admin")
    GEOSERVER_ADMIN_PASSWORD = _get_env_variable("GEOSERVER_ADMIN_PASSWORD", default="geoserver")

    # The twin's one public origin behind an ingress, e.g. "https://twin.example.org": browsers then reach the backend
    # at <url>/api and GeoServer at <url>/geoserver. Unset: BACKEND_HOST:BACKEND_PORT and GEOSERVER_HOST:GEOSERVER_PORT.
    EDDIE_PUBLIC_URL = (_get_env_variable("EDDIE_PUBLIC_URL", allow_empty=True) or "").rstrip("/")

    # Comma-separated origins of browser apps hosted elsewhere that may call the backend, e.g. Terria on
    # http://localhost:3001 in development. Unset: CORS is off, as a twin behind one ingress needs no CORS.
    EDDIE_CORS_ORIGINS = (_get_env_variable("EDDIE_CORS_ORIGINS", allow_empty=True) or "").replace(",", " ").split()

    EDDIE_INSTANCE_TITLE = _get_env_variable(
        "EDDIE_INSTANCE_TITLE", default="Environmental Digital Data Intelligence Engine (EDDIE) Core"
    )

    # CRS to reproject uploaded GeoTIFFs to for display, e.g. "EPSG:3857" for web mercator. Unset: copied as is.
    DISPLAY_CRS = _get_env_variable("DISPLAY_CRS", allow_empty=True)

    # If False, get_terria_catalog leaves out the GeoServer workspace groups. Plugin catalog() groups are always served
    EDDIE_AUTOSERVE_CATALOG = _get_bool_env_variable("EDDIE_AUTOSERVE_CATALOG", default=True)

    # CRS core processing runs in, e.g. "EPSG:32759". Unset: derived from the area of interest, else EPSG:4326.
    WORKING_CRS = _get_env_variable("EDDIE_WORKING_CRS", allow_empty=True)

    IS_ON_GITHUB_ACTIONS = _get_bool_env_variable("GITHUB_ACTIONS", default=False)

    # Optional NZ data provider APIs from `eddie.digitaltwin.nz_providers
    STATSNZ_API_KEY = _get_env_variable("STATSNZ_API_KEY", allow_empty=True)
    LINZ_API_KEY = _get_env_variable("LINZ_API_KEY", allow_empty=True)
    MFE_API_KEY = _get_env_variable("MFE_API_KEY", allow_empty=True)
