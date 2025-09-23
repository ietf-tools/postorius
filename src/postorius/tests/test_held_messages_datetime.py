# -*- coding: utf-8 -*-
# Copyright (C) 2017-2023 by the Free Software Foundation, Inc.
#
# This file is part of Postorius.
#
# Postorius is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# Postorius is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along with
# Postorius.  If not, see <http://www.gnu.org/licenses/>.
#
from django.template import Context, Template
from django.test import SimpleTestCase, override_settings
from django.utils.formats import reset_format_cache


TEMPLATE_SRC = (
    """
    {% load date_helpers %}
    {% load tz %}
    {% with value=held_date %}
      {{ value|datetime_parse|localtime|date:"DATETIME_FORMAT" }}
    {% endwith %}
    """
)


class TestHeldMessagesDatetimeRendering(SimpleTestCase):
    def _render(self, held_date_str):
        tpl = Template(TEMPLATE_SRC)
        return tpl.render(Context({"held_date": held_date_str})).strip()

    @override_settings(
        TIME_ZONE="UTC",
        USE_TZ=True,
        DATETIME_FORMAT="N j, Y, P"
    )
    def test_held_date_renders_in_utc(self):
        reset_format_cache()
        held_date_utc = "2024-03-10T01:30:00"
        rendered = self._render(held_date_utc)
        self.assertEqual(rendered, "March 10, 2024, 1:30 a.m.")

    @override_settings(
        TIME_ZONE="America/New_York",
        USE_TZ=True,
        DATETIME_FORMAT="N j, Y, P",
    )
    def test_held_date_renders_in_america_new_york(self):
        reset_format_cache()
        held_date_utc = "2024-03-10T06:30:00"
        rendered = self._render(held_date_utc)
        self.assertEqual(rendered, "March 10, 2024, 1:30 a.m.")
