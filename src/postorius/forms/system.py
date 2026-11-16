# -*- coding: utf-8 -*-
# Copyright (C) 2020-2023 by the Free Software Foundation, Inc.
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

import re

from django import forms
from django.core.validators import validate_email
from django.utils.translation import gettext_lazy as _


class AddBanForm(forms.Form):
    """Ban an email address or regular expression."""

    email = forms.CharField(
        label=_('Add ban'),
        help_text=_(
            'You can ban a single email address or use a regular expression '
            'to match similar email addresses.'
        ),
        error_messages={
            'required': _('Please enter an email address.'),
            'invalid': _('Please enter a valid email address.'),
        },
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            return email

        try:
            validate_email(email)
        except forms.ValidationError:
            try:
                re.compile(email)
            except re.error:
                raise forms.ValidationError(
                    _(
                        'Please enter a valid email address'
                        ' or regular expression.'
                    )
                )

        return email
