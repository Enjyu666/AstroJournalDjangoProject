from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import CustomUser
from equipment.models import Equipment


class EquipmentTets(TestCase):

    def setUp(self):
        Group.objects.create(name='Catalogue Viewers')


    def test_equipment_list_requires_login(self):

        response = self.client.get(reverse('equipment:equipment_list'))

        login_redirect_url = f"{reverse('login')}?next={reverse('equipment:equipment_list')}"

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, login_redirect_url)


    def test_users_see_only_their_own_equipment(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        baker.make(
            Equipment,
            name='My First Telescope',
            equipment_type='Telescope',
            user=user_1
        )

        baker.make(
            Equipment,
            name='My First Binoculars',
            equipment_type='Binoculars',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('equipment:equipment_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My first telescope')
        self.assertNotContains(response, 'My first binoculars')


