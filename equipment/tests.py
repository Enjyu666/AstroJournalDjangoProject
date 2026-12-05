from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import CustomUser
from equipment.models import Equipment


class EquipmentTests(TestCase):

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


    def test_users_cannot_access_other_users_equipment(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        equipment = baker.make(
            Equipment,
            name = 'User_2 Telescope',
            equipment_type='Telescope',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('equipment:details', kwargs={'pk': equipment.pk}))

        self.assertEqual(response.status_code, 404)


    def test_users_cannot_edit_other_users_equipment(self):
        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        equipment = baker.make(
            Equipment,
            name='User_2 Telescope',
            equipment_type='Telescope',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('equipment:edit', kwargs={'pk': equipment.pk}))

        self.assertEqual(response.status_code, 404)


    def test_users_cannot_delete_other_users_equipment(self):
        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        equipment = baker.make(
            Equipment,
            name='User_2 Telescope',
            equipment_type='Telescope',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.post(reverse('equipment:delete', kwargs={'pk': equipment.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Equipment.objects.filter(pk=equipment.pk).exists())


    def test_created_equipment_belongs_to_logged_user(self):

        user = baker.make(CustomUser)
        self.client.force_login(user)

        equipment_data = {
            'name': 'My New Telescope',
            'equipment_type': 'Telescope',
            'brand': 'Celestron',
            'equipment_specs': '130mm',
            'accessories': 'Tripod'
        }

        response = self.client.post(reverse('equipment:create'), equipment_data)

        new_equipment = Equipment.objects.get(name='My new telescope')

        self.assertRedirects(response, reverse('equipment:equipment_list'))
        self.assertEqual(new_equipment.user, user)


    def test_users_can_edit_their_equipment(self):

        user = baker.make(CustomUser)

        equipment = baker.make(
            Equipment,
            name='My Old Telescope',
            equipment_type='Telescope',
            user=user
        )

        self.client.force_login(user)

        updated_equipment = {
            'name': 'My New Telescope',
            'equipment_type': 'Telescope',
            'brand': 'Celestron',
            'equipment_specs': '130mm',
            'accessories': 'Tripod'
        }

        response = self.client.post(
            reverse('equipment:edit', kwargs={'pk': equipment.pk}), updated_equipment
        )

        equipment.refresh_from_db()

        self.assertRedirects(response, reverse('equipment:equipment_list'))
        self.assertEqual(equipment.name, 'My new telescope')
        self.assertEqual(equipment.equipment_specs, '130mm')


    def test_users_can_delete_their_equipment(self):

        user = baker.make(CustomUser)

        equipment = baker.make(
            Equipment,
            name='My Old Telescope',
            equipment_type='Telescope',
            user=user
        )

        self.client.force_login(user)

        response = self.client.post(reverse('equipment:delete', kwargs={'pk': equipment.pk}))

        self.assertRedirects(response, reverse('equipment:equipment_list'))
        self.assertFalse(Equipment.objects.filter(pk=equipment.pk).exists())


    def test_equipment_filter_by_type(self):

        user = baker.make(CustomUser)

        baker.make(
            Equipment,
            name='My Old Telescope',
            equipment_type='Telescope',
            user=user
        )

        baker.make(
            Equipment,
            name='My Binoculars',
            equipment_type='Binoculars',
            user=user
        )

        self.client.force_login(user)

        response = self.client.get(reverse('equipment:filter'), {'type': 'Binoculars'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My binoculars')
        self.assertNotContains(response, 'My telescope')






