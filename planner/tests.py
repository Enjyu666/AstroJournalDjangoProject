from datetime import timedelta

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from model_bakery import baker

from accounts.models import CustomUser
from objects.models import CelestialObject
from planner.models import ObservationTarget


class PlannerTests(TestCase):

    def setUp(self):
        Group.objects.create(name='Catalogue Viewers')


    def test_users_see_only_their_own_targets(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        baker.make(
            ObservationTarget,
            user=user_1,
            scheduled_date=timezone.localdate(),
            notes='My target'
        )

        baker.make(
            ObservationTarget,
            user=user_2,
            scheduled_date=timezone.localdate(),
            notes='Other target'
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('planner:calendar'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My target')
        self.assertNotContains(response, 'Other target')


    def test_users_cannot_edit_other_users_target(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)
        target = baker.make(ObservationTarget, user=user_2)

        self.client.force_login(user_1)

        response = self.client.get(reverse('planner:edit_target', kwargs={'pk': target.pk}))

        self.assertEqual(response.status_code, 404)


    def test_users_cannot_delete_other_users_target(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)
        target = baker.make(ObservationTarget, user=user_2)

        self.client.force_login(user_1)

        response = self.client.post(reverse('planner:delete_target', kwargs={'pk': target.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(ObservationTarget.objects.filter(pk=target.pk).exists())


    def test_created_target_belongs_to_logged_user(self):

        user = baker.make(CustomUser)
        celestial_object = baker.make(CelestialObject, name='Jupiter')
        target_date = timezone.localdate() + timedelta(days=2)

        self.client.force_login(user)

        response = self.client.post(
            reverse('planner:create_target', kwargs={
                'year': target_date.year,
                'month': target_date.month,
                'day': target_date.day
            }),
            {
                'celestial_object': celestial_object.pk,
                'notes': 'Observe Jupiter'
            }
        )

        target = ObservationTarget.objects.get(user=user, celestial_object=celestial_object)

        self.assertRedirects(
            response,
        f'/planner/?month={target_date.month}&year={target_date.year}'

        )
        self.assertEqual(target.scheduled_date, target_date)


    def test_users_cannot_create_target_for_past_date(self):

        user = baker.make(CustomUser)
        target_date = timezone.localdate() - timedelta(days=1)

        self.client.force_login(user)

        response = self.client.get(
            reverse('planner:create_target', kwargs={
                'year': target_date.year,
                'month': target_date.month,
                'day': target_date.day
            })
        )

        self.assertRedirects(
            response,
            f'/planner/?month={target_date.month}&year={target_date.year}'
        )
        self.assertFalse(ObservationTarget.objects.filter(user=user).exists())