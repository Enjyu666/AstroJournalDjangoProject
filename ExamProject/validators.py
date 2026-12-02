from PIL import Image
from django.core.exceptions import ValidationError


def validate_image(image):

    IMG_SIZE_MB = 5
    ALLOWED_IMG_FORMATS = ['JPEG', 'PNG']

    if image.size > IMG_SIZE_MB * 1024 * 1024:
        raise ValidationError(f'Image size cannot exceed {IMG_SIZE_MB}MB.')

    try:
        img = Image.open(image)

        if img.format not in ALLOWED_IMG_FORMATS:
            raise ValidationError(f'Only {", ".join(ALLOWED_IMG_FORMATS)} images are allowed.')

        img.verify()

    except (ValueError, OSError):
        raise ValidationError('Please upload a valid image.')

    image.seek(0)
