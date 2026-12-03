from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import CustomUser, UserProfile


class RegistrationTests(TestCase):

    def setUp(self):
        Group.objects.create(name='Catalogue Viewers')
        self.registration_data = {
            'username': 'testuser',
            'email': 'test@email.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password1': 'testPassword123$',
            'password2': 'testPassword123$'
        }


    def test_user_can_register(self):

        response = self.client.post(reverse('register'), self.registration_data)
        new_user = CustomUser.objects.get(username='testuser')
        new_user_profile = UserProfile.objects.get(user=new_user)

        self.assertRedirects(response, reverse('login'))
        self.assertTrue(new_user)
        self.assertFalse(new_user_profile.is_public)


    def test_duplicate_username_registration_fails(self):

        first_response = self.client.post(
            reverse('register'), self.registration_data
        )
        user = CustomUser.objects.get(username='testuser')

        duplicate_user_data = self.registration_data.copy()
        duplicate_user_data['email'] = 'another@email.com'

        response = self.client.post(
            reverse('register'), duplicate_user_data
        )

        self.assertRedirects(first_response, reverse('login'))
        self.assertTrue(user)
        self.assertEqual(response.status_code, 200)
        self.assertIn('username', response.context['form'].errors)
        self.assertEqual(CustomUser.objects.count(), 1)


    def test_user_added_to_catalogue_viewer_group(self):

        self.client.post(reverse('register'), self.registration_data)

        new_user = CustomUser.objects.get(username='testuser')

        self.assertTrue(new_user.groups.filter(name='Catalogue Viewers').exists())


    def test_user_can_access_their_own_private_profile(self):
        user = baker.make(
            CustomUser,
            username='testuser',
            password='testPassword123$'
        )
        user.set_password('testPassword123$')
        user.save()

        login_successful = self.client.login(username=user.username, password='testPassword123$')

        self.assertTrue(login_successful)


    def test_other_user_cannot_access_private_profile(self):

        profile_owner = baker.make(CustomUser)
        profile_owner.set_password('testPassword123$')
        profile_owner.save()

        other_user = baker.make(CustomUser)
        other_user.set_password('testPassword123$')
        other_user.save()

        self.client.login(username=other_user.username, password='testPassword123$')

        response = self.client.get(reverse('profile', kwargs={'username': profile_owner.username}))

        self.assertEqual(response.status_code, 404)

