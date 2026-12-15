# -*- coding: utf-8 -*-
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
Find the data files that ship inside an installed Python package, such as templates, styles and instructions.

EDDIE core and its plugins run in processes whose working directory is not the package's repository, e.g. the
Celery worker. A path like "src/my_plugin/templates/x.html" then points at nothing, so files are found through
the installed package instead.
"""

import importlib.resources
import pathlib
from types import ModuleType


def package_path(package: str | ModuleType, relative_path: pathlib.Path) -> pathlib.Path:
    """
    Get the path of a file that ships inside an installed package, wherever the process is running from.
    The package must be installed on the filesystem as pip does, and not be inside a zip file.

    Parameters
    ----------
    package : str | ModuleType
        The package that the file ships in, as its import name or the imported package, e.g. "eddie_otakaro".
        This must be a package that has an `__init__.py`, and not one of its modules.
    relative_path : pathlib.Path
        The path of the file relative to the package, e.g. Path("templates/report.html").

    Returns
    -------
    pathlib.Path
        The absolute path of the file in the installed package. It is not checked that the file exists.

    Raises
    ------
    ValueError
        If `relative_path` is absolute or leaves the package with "..",
        or if the package is not installed as plain files on the filesystem.
    """
    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise ValueError(f"Expected a path relative to the package, without '..', but got '{relative_path}'.")
    package_directory = importlib.resources.files(package)
    if not isinstance(package_directory, pathlib.Path):
        raise ValueError(f"Package '{package}' is not installed as files on the filesystem, so it has no file paths.")
    return package_directory / relative_path
