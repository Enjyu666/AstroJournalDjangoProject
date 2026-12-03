from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import CustomUser
from objects.models import CelestialObject


class ObjectsTests(TestCase):

    def setUp(self):
        self.celestial_object = baker.make(CelestialObject, name='Mars', object_type='Planet')

        Group.objects.create(name='Catalogue Viewers')


    def test_object_catalogue_is_public(self):

        response = self.client.get(reverse('objects:object_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mars')


    def test_object_details_are_public(self):

        response = self.client.get(reverse('objects:details', kwargs={'pk': self.celestial_object.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mars')


    def test_no_permissions_user_cannot_create_object(self):

        user = baker.make(CustomUser)
        user.set_password('testPassword123$')
        user.save()

        self.client.login(username=user.username, password='testPassword123$')

        response = self.client.get(reverse('objects:create'))

        self.assertEqual(response.status_code, 403)


    def test_no_permissions_user_cannot_edit_object(self):
        user = baker.make(CustomUser)
        user.set_password('testPassword123$')
        user.save()

        self.client.login(username=user.username, password='testPassword123$')

        response = self.client.get(reverse('objects:edit', kwargs={'pk': self.celestial_object.pk}))

        self.assertEqual(response.status_code, 403)


    def test_no_permissions_user_cannot_delete_object(self):
        user = baker.make(CustomUser)
        user.set_password('testPassword123$')
        user.save()

        self.client.login(username=user.username, password='testPassword123$')

        response = self.client.get(reverse('objects:delete', kwargs={'pk': self.celestial_object.pk}))

        self.assertEqual(response.status_code, 403)


    def test_user_can_add_object_to_favourites(self):
        user = baker.make(CustomUser)
        user.set_password('testPassword123$')
        user.save()

        self.client.login(username=user.username, password='testPassword123$')

        response = self.client.post(reverse('objects:favourite', kwargs={'pk': self.celestial_object.pk}))

        self.assertRedirects(response, reverse('objects:details', kwargs={'pk': self.celestial_object.pk}))
        self.assertTrue(user.profile.favourite_objects.filter(pk=self.celestial_object.pk).exists())


    def test_user_can_remove_object_from_favourites(self):
        user = baker.make(CustomUser)
        user.set_password('testPassword123$')
        user.save()

        self.client.login(username=user.username, password='testPassword123$')

        user.profile.favourite_objects.add(self.celestial_object)

        response = self.client.post(reverse('objects:favourite', kwargs={'pk': self.celestial_object.pk}))

        self.assertRedirects(response, reverse('objects:details', kwargs={'pk': self.celestial_object.pk}))
        self.assertFalse(user.profile.favourite_objects.filter(pk=self.celestial_object.pk).exists())


    def test_user_favourites_list_shows_favourited_objects(self):
        user = baker.make(CustomUser)
        user.set_password('testPassword123$')
        user.save()

        self.client.login(username=user.username, password='testPassword123$')

        user.profile.favourite_objects.add(self.celestial_object)

        response = self.client.get(reverse('objects:favourites'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mars')


    def test_object_search_filters_by_name(self):

        baker.make(CelestialObject, name='Jupiter', object_type='Planet')

        response = self.client.get(reverse('objects:object_list'), {'q': 'Jup'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jupiter')
        self.assertNotContains(response, 'Mars')


    def test_object_type_filter(self):

        baker.make(CelestialObject, name='Andromeda', object_type='Galaxy')

        response = self.client.get(reverse('objects:object_list'), {'type': 'Galaxy'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Andromeda')
        self.assertNotContains(response, 'Mars')







