from rest_framework.generics import ListAPIView, RetrieveAPIView

from objects.models import CelestialObject
from objects.api.serializers import CelestialObjectSerializer


class CelestialObjectListAPIView(ListAPIView):
    queryset = CelestialObject.objects.all()
    serializer_class = CelestialObjectSerializer


class CelestialObjectRetrieveAPIView(RetrieveAPIView):
    queryset = CelestialObject.objects.all()
    serializer_class = CelestialObjectSerializer