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
Unit tests for `eddie.digitaltwin.caching.find_cached_result`, using a mocked database connection.
These cover the lookup path itself, which regressed when the table name was read from a nonexistent
`ProcessCache.name` attribute and the result was read from `row.id` although only `output_id` is selected.
"""

from types import SimpleNamespace
import unittest
from unittest import mock

import geopandas as gpd
from shapely.geometry import box

from eddie.digitaltwin.caching import cache_common, find_cached_result as find_cached_result_module
from eddie.digitaltwin.caching.find_cached_result import find_cached_result

PROCESS_ID = "plugin.process"
PROCESS_PARAMETERS = {"scenario": "baseline"}


class FindCachedResultTest(unittest.TestCase):
    """Tests for find_cached_result."""

    def setUp(self):
        # Module-level state shared across the process, reset so tests are independent of each other.
        cache_common._spatial_containment_opt_in.clear()
        self.conn = mock.MagicMock()
        engine = mock.MagicMock()
        engine.connect.return_value.__enter__.return_value = self.conn
        self.table_exists = mock.patch.object(find_cached_result_module, "check_table_exists", return_value=True)
        self.check_table_exists = self.table_exists.start()
        self.get_database = mock.patch.object(
            find_cached_result_module.setup_environment, "get_database", return_value=engine
        ).start()
        self.addCleanup(mock.patch.stopall)
        self.addCleanup(cache_common._spatial_containment_opt_in.clear)

    def _set_row(self, row: SimpleNamespace | None) -> None:
        """Set what the database returns for the lookup query. The row has only the columns that the query selects."""
        self.conn.execute.return_value.fetchone.return_value = row

    def _executed_sql(self) -> str:
        """Get the SQL of the lookup query that was run."""
        return str(self.conn.execute.call_args.args[0])

    def test_returns_none_when_table_does_not_exist(self):
        self.check_table_exists.return_value = False

        self.assertIsNone(find_cached_result(PROCESS_ID, PROCESS_PARAMETERS))

        self.check_table_exists.assert_called_once_with(self.conn, cache_common.ProcessCache.__tablename__)
        self.conn.execute.assert_not_called()

    def test_returns_none_when_no_cached_result_matches(self):
        self._set_row(None)

        self.assertIsNone(find_cached_result(PROCESS_ID, PROCESS_PARAMETERS))

    def test_returns_output_id_of_matching_row(self):
        # The row has only an output_id, like a real row from `SELECT output_id`, so reading `row.id` would fail.
        self._set_row(SimpleNamespace(output_id="42"))

        self.assertEqual("42", find_cached_result(PROCESS_ID, PROCESS_PARAMETERS))

    def test_queries_the_process_cache_table(self):
        self._set_row(None)

        find_cached_result(PROCESS_ID, PROCESS_PARAMETERS)

        self.assertIn(f"FROM {cache_common.ProcessCache.__tablename__}", self._executed_sql())

    def test_without_aoi_only_matches_rows_with_no_aoi(self):
        self._set_row(None)

        find_cached_result(PROCESS_ID, PROCESS_PARAMETERS)

        self.assertIn("aoi IS NULL", self._executed_sql())

    def test_aoi_requires_exact_match_by_default(self):
        self._set_row(None)
        aoi = gpd.GeoDataFrame(geometry=[box(0, 0, 1, 1)], crs=4326)

        find_cached_result(PROCESS_ID, PROCESS_PARAMETERS, aoi=aoi)

        self.assertIn("ST_Equals(aoi", self._executed_sql())
        self.assertNotIn("ST_Contains", self._executed_sql())

    def test_aoi_uses_containment_when_process_opted_in(self):
        self._set_row(None)
        cache_common.register_spatial_containment(PROCESS_ID)
        aoi = gpd.GeoDataFrame(geometry=[box(0, 0, 1, 1)], crs=4326)

        find_cached_result(PROCESS_ID, PROCESS_PARAMETERS, aoi=aoi)

        self.assertIn("ST_Contains(aoi", self._executed_sql())
        self.assertNotIn("ST_Equals", self._executed_sql())


if __name__ == "__main__":
    unittest.main()
