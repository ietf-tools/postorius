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
from django.utils import timezone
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
        USE_L10N=False,
        DATETIME_FORMAT="Y-m-d H:i",
    )
    def test_held_date_renders_in_utc(self):
        reset_format_cache()
        # Input is naive ISO-like string (Mailman API typical),
        # assumed UTC by filter
        held_date = "2024-03-10T01:30:00"
        with timezone.override("UTC"):
            rendered = self._render(held_date)
        self.assertEqual(rendered, "2024-03-10 01:30")

    @override_settings(
        TIME_ZONE="America/New_York",
        USE_TZ=True,
        USE_L10N=False,
        DATETIME_FORMAT="Y-m-d H:i",
    )
    def test_held_date_renders_in_america_new_york(self):
        reset_format_cache()
        # Choose a UTC time that crosses DST boundary when converted
        # to New York time 2024-03-10 06:30 UTC -> 2024-03-10 01:30 EST
        # (before spring forward at 02:00)
        held_date_utc = "2024-03-10T06:30:00"
        with timezone.override("America/New_York"):
            rendered = self._render(held_date_utc)
        self.assertEqual(rendered, "2024-03-10 01:30")
