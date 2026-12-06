from datetime import timedelta
from io import BytesIO

from PIL import Image
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from model_bakery import baker

from ExamProject.validators import validate_image, ALLOWED_IMG_FORMATS, IMG_SIZE_MB
from accounts.models import CustomUser
from equipment.models import Equipment
from objects.models import CelestialObject
from observations.models import ObservationLog
from observations.validators import validate_not_future


class ObservationTests(TestCase):

    def setUp(self):
        Group.objects.create(name='Catalogue Viewers')

    def test_observation_list_requires_login(self):

        response = self.client.get(reverse('observations:observation_list'))

        login_redirect_url = f"{reverse('login')}?next={reverse('observations:observation_list')}"

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, login_redirect_url)


    def test_users_see_only_their_own_observationlog(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        baker.make(
            ObservationLog,
            notes='User_1 notes',
            user=user_1
        )

        baker.make(
            ObservationLog,
            notes='User_2 notes',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('observations:observation_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'User_1 notes')
        self.assertNotContains(response, 'User_2 notes')


    def test_users_cannot_access_other_users_observationlog(self):

        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        observation = baker.make(
            ObservationLog,
            notes='User_2 notes',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('observations:details', kwargs={'pk': observation.pk}))

        self.assertEqual(response.status_code, 404)


    def test_users_cannot_edit_other_users_observationlog(self):
        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        observation = baker.make(
            ObservationLog,
            notes='User_2 notes',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.get(reverse('observations:edit', kwargs={'pk': observation.pk}))

        self.assertEqual(response.status_code, 404)

    def test_users_cannot_delete_other_users_observationlog(self):
        user_1, user_2 = baker.make(CustomUser, _quantity=2)

        observation = baker.make(
            ObservationLog,
            notes='User_2 notes',
            user=user_2
        )

        self.client.force_login(user_1)

        response = self.client.post(reverse('observations:delete', kwargs={'pk': observation.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(ObservationLog.objects.filter(pk=observation.pk).exists())


    def test_created_observation_belongs_to_logged_user(self):

        user = baker.make(CustomUser)
        celestial_object = baker.make(CelestialObject, name='Jupiter')
        equipment = baker.make(Equipment, user=user)

        self.client.force_login(user)

        observation_data = {
            'celestial_object': celestial_object.pk,
            'date_observed': '2026-12-05 15:25',
            'location': 'Plovdiv, BG',
            'equipment': [equipment.pk],
            'notes': 'Clear sky'
        }

        response = self.client.post(reverse('observations:create'), observation_data)

        new_observation = ObservationLog.objects.get(celestial_object=celestial_object)

        self.assertRedirects(response, reverse('observations:observation_list'))
        self.assertEqual(new_observation.user, user)


    def test_users_can_edit_their_observation(self):

        user = baker.make(CustomUser)
        celestial_object = baker.make(CelestialObject, name='Jupiter')
        equipment = baker.make(Equipment, user=user)

        observation = baker.make(
            ObservationLog,
            notes='My notes',
            user=user
        )

        self.client.force_login(user)

        updated_observation_data = {
            'celestial_object': celestial_object.pk,
            'date_observed': '2026-12-05 15:25',
            'location': 'Plovdiv, BG',
            'equipment': [equipment.pk],
            'notes': 'Clear sky'
        }

        response = self.client.post(
            reverse('observations:edit', kwargs={'pk': observation.pk}), updated_observation_data
        )

        observation.refresh_from_db()

        self.assertRedirects(response, reverse('observations:observation_list'))
        self.assertEqual(observation.celestial_object, celestial_object)
        self.assertEqual(observation.notes, 'Clear sky')


    def test_users_can_delete_their_observation(self):

        user = baker.make(CustomUser)

        observation = baker.make(
            ObservationLog,
            notes='My notes',
            user=user
        )

        self.client.force_login(user)

        response = self.client.post(reverse('observations:delete', kwargs={'pk': observation.pk}))

        self.assertRedirects(response, reverse('observations:observation_list'))
        self.assertFalse(ObservationLog.objects.filter(pk=observation.pk).exists())


    def test_observation_filter_by_object_type(self):

        user = baker.make(CustomUser)

        satellite = baker.make(
            CelestialObject,
            object_type=CelestialObject.ObjectTypeChoice.SATELLITE,
        )

        nebula = baker.make(
            CelestialObject,
            object_type=CelestialObject.ObjectTypeChoice.NEBULA,

        )

        baker.make(
            ObservationLog,
            celestial_object=satellite,
            notes='Satellite observation',
            user=user
        )

        baker.make(
            ObservationLog,
            celestial_object=nebula,
            notes='Nebula observation',
            user=user
        )

        self.client.force_login(user)

        response = self.client.get(reverse('observations:filter'), {'type': CelestialObject.ObjectTypeChoice.NEBULA})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nebula observation')
        self.assertNotContains(response, 'Satellite observation')


    def test_past_observation_date_is_valid(self):

        past_date = timezone.now() - timedelta(days=1)

        try:
            validate_not_future(past_date)
        except ValidationError:
            self.fail('Past observation dates should be valid.')


    def test_future_observation_date_is_not_valid(self):

        future_date = timezone.now() + timedelta(days=1)

        with self.assertRaises(ValidationError):
            validate_not_future(future_date)





def create_test_image(img_format):

    image = Image.new('RGB', (100, 100))
    image_file = BytesIO()
    image.save(image_file, format=img_format)

    return SimpleUploadedFile(
        f'test.{img_format.lower()}',
        image_file.getvalue(),
        content_type=f'image/{img_format.lower()}'
    )


class ImageValidatorTests(TestCase):

    def test_valid_jpeg_image_is_accepted(self):

        image = create_test_image('JPEG')

        validate_image(image)


    def test_valid_png_image_is_accepted(self):

        image = create_test_image('PNG')

        validate_image(image)

    def test_gif_image_is_rejected(self):

        image = create_test_image('GIF')

        with self.assertRaisesMessage(
            ValidationError,
            f'Only {", ".join(ALLOWED_IMG_FORMATS)} images are allowed.'
        ):
            validate_image(image)


    def test_invalid_image_is_rejected(self):

        image = SimpleUploadedFile(
            'invalid.jpg',
            b'This is not an image',
            content_type='image/jpeg'
        )

        with self.assertRaisesMessage(
            ValidationError,
            'Please upload a valid image.'
        ):
            validate_image(image)

    def test_image_over_size_limit_is_rejected(self):

        image = SimpleUploadedFile(
            'large.jpg',
            b'x' * (IMG_SIZE_MB * 1024 * 1024 + 1),
            content_type='image/jpeg'
        )

        with self.assertRaisesMessage(
            ValidationError,
            f'Image size cannot exceed {IMG_SIZE_MB}MB.'
        ):
            validate_image(image)

