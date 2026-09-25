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


from django.contrib.auth.models import User

from allauth.account.models import EmailAddress

from postorius.auth.utils import set_list_access_props, user_is_in_list_roster
from postorius.tests.utils import ViewTestCase


class AuthTestCase(ViewTestCase):
    def setUp(self):
        super().setUp()
        self.domain = self.mm_client.create_domain('example.com')
        self.mlist = self.domain.create_list('authlist')
        self.user1 = User.objects.create_user(
            'aperson', 'aperson@example.com', 'pass'
        )
        EmailAddress.objects.create(
            user=self.user1, email=self.user1.email, verified=True
        )
        self.user2 = User.objects.create_user(
            'bperson', 'BPERSON@example.com', 'pass'
        )
        EmailAddress.objects.create(
            user=self.user2, email=self.user2.email, verified=True
        )
        self.mlist.subscribe(
            'APERSON@example.com',
            pre_verified=True,
            pre_confirmed=True,
            pre_approved=True,
        )
        self.mlist.subscribe(
            'bperson@example.com',
            pre_verified=True,
            pre_confirmed=True,
            pre_approved=True,
        )

    def test_user_in_roster_case_sensitivity(self):
        # Test that if Core stores the email adddress with Upper case letters
        # and Postorius stores it in lower case, the matching works.
        self.assertTrue(
            user_is_in_list_roster(self.user1, self.mlist, 'member')
        )

        self.assertTrue(
            user_is_in_list_roster(self.user2, self.mlist, 'member')
        )


class SetListAccessPropsRosterVisibilityTest(ViewTestCase):
    """Tests for set_list_access_props()'s show_list_members computation
    for each member_roster_visibility setting."""

    def setUp(self):
        super().setUp()
        self.domain = self.mm_client.create_domain('example.com')
        self.mlist = self.domain.create_list('roster')
        self.owner = User.objects.create_user(
            'owner', 'owner@example.com', 'pass'
        )
        self.moderator = User.objects.create_user(
            'moderator', 'moderator@example.com', 'pass'
        )
        self.member = User.objects.create_user(
            'member', 'member@example.com', 'pass'
        )
        self.nonmember = User.objects.create_user(
            'nonmember', 'nonmember@example.com', 'pass'
        )
        for user in (
            self.owner,
            self.moderator,
            self.member,
            self.nonmember,
        ):
            EmailAddress.objects.create(
                user=user, email=user.email, verified=True
            )
        self.mlist.add_owner('owner@example.com')
        self.mlist.add_moderator('moderator@example.com')
        self.mlist.subscribe(
            'member@example.com',
            pre_verified=True,
            pre_confirmed=True,
            pre_approved=True,
        )

    def _show_list_members_for(self, user):
        # A fresh User instance is used for each check so that the cached
        # is_list_owner/is_list_moderator/show_list_members attributes set
        # by set_list_access_props() don't leak between calls.
        fresh_user = User.objects.get(pk=user.pk)
        set_list_access_props(fresh_user, self.mlist)
        return fresh_user.show_list_members

    def test_moderators_visibility(self):
        self.mlist.settings['member_roster_visibility'] = 'moderators'
        self.mlist.settings.save()
        self.assertTrue(self._show_list_members_for(self.owner))
        self.assertTrue(self._show_list_members_for(self.moderator))
        self.assertFalse(self._show_list_members_for(self.member))
        self.assertFalse(self._show_list_members_for(self.nonmember))

    def test_members_visibility(self):
        self.mlist.settings['member_roster_visibility'] = 'members'
        self.mlist.settings.save()
        self.assertTrue(self._show_list_members_for(self.owner))
        self.assertTrue(self._show_list_members_for(self.moderator))
        self.assertTrue(self._show_list_members_for(self.member))
        self.assertFalse(self._show_list_members_for(self.nonmember))

    def test_public_visibility(self):
        self.mlist.settings['member_roster_visibility'] = 'public'
        self.mlist.settings.save()
        self.assertTrue(self._show_list_members_for(self.owner))
        self.assertTrue(self._show_list_members_for(self.moderator))
        self.assertTrue(self._show_list_members_for(self.member))
        self.assertTrue(self._show_list_members_for(self.nonmember))
