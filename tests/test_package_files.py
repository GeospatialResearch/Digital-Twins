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

"""Unit tests for `eddie.package_files`: finding files inside an installed package, whatever the working directory."""

import importlib.resources.abc
import os
import pathlib
import tempfile
import unittest
from unittest import mock

import eddie
from eddie.package_files import package_path

# A file that ships inside the eddie package, to use as an example.
EXAMPLE_FILE = pathlib.Path("geoserver/templates/geotiff_coverage_template.xml")


class TestPackagePath(unittest.TestCase):
    """`package_path` finds files through the installed package and not through the working directory."""

    def setUp(self):
        self.original_directory = os.getcwd()
        self.other_directory = tempfile.TemporaryDirectory()
        os.chdir(self.other_directory.name)
        self.addCleanup(self.other_directory.cleanup)
        self.addCleanup(os.chdir, self.original_directory)

    def test_finds_a_file_from_another_working_directory(self):
        path = package_path("eddie", EXAMPLE_FILE)
        self.assertTrue(path.is_file())

    def test_accepts_the_imported_package_as_well_as_its_name(self):
        self.assertEqual(package_path("eddie", EXAMPLE_FILE), package_path(eddie, EXAMPLE_FILE))

    def test_returns_an_absolute_path_inside_the_package(self):
        path = package_path("eddie", EXAMPLE_FILE)
        self.assertTrue(path.is_absolute())
        self.assertEqual(pathlib.Path(eddie.__file__).parent / EXAMPLE_FILE, path)

    def test_keeps_the_file_name(self):
        self.assertEqual("geotiff_coverage_template", package_path("eddie", EXAMPLE_FILE).stem)

    def test_missing_file_is_not_an_error_until_it_is_used(self):
        path = package_path("eddie", pathlib.Path("does_not_exist.txt"))
        self.assertFalse(path.exists())

    def test_absolute_path_is_rejected(self):
        absolute_path = pathlib.Path(self.other_directory.name).resolve()
        with self.assertRaises(ValueError):
            package_path("eddie", absolute_path)

    def test_path_leaving_the_package_is_rejected(self):
        with self.assertRaises(ValueError):
            package_path("eddie", pathlib.Path("../pyproject.toml"))

    def test_path_with_parent_directory_inside_is_rejected(self):
        with self.assertRaises(ValueError):
            package_path("eddie", pathlib.Path("geoserver/../config.py"))

    def test_unknown_package_is_an_error(self):
        with self.assertRaises(ModuleNotFoundError):
            package_path("eddie_package_that_is_not_installed", pathlib.Path("x.txt"))

    def test_package_that_is_not_plain_files_is_rejected(self):
        # A package inside a zip file gives importlib a Traversable that is not a pathlib.Path, with no file path.
        not_a_path = mock.MagicMock(spec=importlib.resources.abc.Traversable)
        with mock.patch("importlib.resources.files", return_value=not_a_path):
            with self.assertRaises(ValueError):
                package_path("zipped_package", pathlib.Path("data.txt"))


if __name__ == "__main__":
    unittest.main()
