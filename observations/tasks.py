from PIL import Image
from celery import shared_task

from observations.models import ObservationImage


@shared_task
def extract_image_metadata(image_id):
    image = ObservationImage.objects.get(pk=image_id)

    with Image.open(image.image) as img:
        image_width_px = img.width
        image_height_px = img.height
        image_format = img.format

    image_size_bytes = image.image.size
    image_size_mb = round(image_size_bytes / (1024 * 1024), 2)

    image.image_width_px = image_width_px
    image.image_height_px = image_height_px
    image.image_format = image_format
    image.image_size_mb = image_size_mb
    image.save()