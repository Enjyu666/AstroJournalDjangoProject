from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from observations.api.serializers import ObservationLogSerializer
from observations.models import ObservationLog


class ObservationLogListAPIView(ListAPIView):

    def get_queryset(self):
        return ObservationLog.objects.filter(user=self.request.user)

    serializer_class = ObservationLogSerializer
    permission_classes = [IsAuthenticated]