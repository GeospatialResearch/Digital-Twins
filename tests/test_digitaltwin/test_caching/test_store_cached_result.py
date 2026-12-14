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
Unit tests for `eddie.digitaltwin.caching.store_cached_result`, using a mocked database connection.
These cover that a result stored with no `input_version` is stored so that `find_cached_result`'s
"input_version IS NULL" condition matches it. Storing None as the JSON value null instead did not match,
so no lookup ever found a cached result.
"""

import json
import unittest
from unittest import mock

from sqlalchemy.dialects import postgresql

from eddie.digitaltwin.caching import cache_common, store_cached_result as store_cached_result_module
from eddie.digitaltwin.caching.store_cached_result import store_cached_result

PROCESS_ID = "plugin.process"
PROCESS_PARAMETERS = {"scenario": "baseline"}


class InputVersionColumnTest(unittest.TestCase):
    """Tests for how the input_version column of the cache table is written to the database."""

    def setUp(self):
        self.dialect = postgresql.dialect()
        column_type = cache_common.ProcessCache.__table__.c.input_version.type
        self.bind = column_type.dialect_impl(self.dialect).bind_processor(self.dialect)

    def test_a_missing_input_version_is_stored_as_sql_null(self):
        # The JSON value null is a string "null" once serialised, which "input_version IS NULL" does not match.
        self.assertIsNone(self.bind(None))

    def test_an_input_version_is_stored_as_json(self):
        stored = self.bind({"forecast_reference_time": "2026-10-06T12:00:00Z"})

        self.assertEqual({"forecast_reference_time": "2026-10-06T12:00:00Z"}, json.loads(stored))

    def test_process_parameters_that_are_none_are_still_stored_as_json_null(self):
        # Only input_version is nullable by design. Parameters are never missing, and may hold None as a value.
        column_type = cache_common.ProcessCache.__table__.c.process_parameters.type
        bind = column_type.dialect_impl(self.dialect).bind_processor(self.dialect)

        self.assertEqual({"location_geojson": None}, json.loads(bind({"location_geojson": None})))


class StoreCachedResultTest(unittest.TestCase):
    """Tests for store_cached_result."""

    def setUp(self):
        self.conn = mock.MagicMock()
        engine = mock.MagicMock()
        engine.connect.return_value.__enter__.return_value = self.conn
        self.create_table = mock.patch.object(store_cached_result_module, "create_table").start()
        mock.patch.object(store_cached_result_module.setup_environment, "get_database", return_value=engine).start()
        self.addCleanup(mock.patch.stopall)

    def _inserted_values(self) -> dict:
        """Get the values of the insert statement that was run."""
        statement = self.conn.execute.call_args.args[0]
        return statement.compile(dialect=postgresql.dialect()).params

    def test_stores_the_result_against_the_process_and_hashed_parameters(self):
        store_cached_result(PROCESS_ID, PROCESS_PARAMETERS, "42")

        values = self._inserted_values()
        self.assertEqual(PROCESS_ID, values["process_id"])
        self.assertEqual(cache_common.compute_params_hash(PROCESS_PARAMETERS), values["params_hash"])
        self.assertEqual("42", values["output_id"])

    def test_without_aoi_or_input_version_those_columns_are_left_empty(self):
        store_cached_result(PROCESS_ID, PROCESS_PARAMETERS, "42")

        values = self._inserted_values()
        self.assertIsNone(values["aoi"])
        self.assertIsNone(values["input_version"])

    def test_creates_the_table_and_commits(self):
        store_cached_result(PROCESS_ID, PROCESS_PARAMETERS, "42")

        self.create_table.assert_called_once_with(self.conn, cache_common.ProcessCache)
        self.conn.commit.assert_called_once()

    def test_returns_the_output_id_unchanged(self):
        self.assertEqual(42, store_cached_result(PROCESS_ID, PROCESS_PARAMETERS, 42))

    def test_output_id_is_stored_as_text(self):
        store_cached_result(PROCESS_ID, PROCESS_PARAMETERS, 42)

        self.assertEqual("42", self._inserted_values()["output_id"])


if __name__ == "__main__":
    unittest.main()
