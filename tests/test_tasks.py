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

"""Unit tests for `eddie.tasks.broker_url`: the Redis URL Celery uses as broker and result backend."""

import unittest

from kombu.utils.url import url_to_parts

from eddie import tasks


class TestBrokerUrl(unittest.TestCase):
    """The URL carries the port and, when set, the percent-encoded password."""

    def test_no_password(self):
        self.assertEqual(tasks.broker_url("localhost", "6379", ""), "redis://localhost:6379/0")

    def test_unset_password(self):
        self.assertEqual(tasks.broker_url("localhost", "6379", None), "redis://localhost:6379/0")

    def test_password_and_port(self):
        self.assertEqual(tasks.broker_url("message_broker", "6380", "s3cret"),
                         "redis://:s3cret@message_broker:6380/0")

    def test_special_characters_survive_url_parsing(self):
        password = "a@b:c/d#e?f%g h"
        parts = url_to_parts(tasks.broker_url("message_broker", "6380", password))
        self.assertEqual((parts.password, parts.hostname, parts.port), (password, "message_broker", 6380))


if __name__ == "__main__":
    unittest.main()
