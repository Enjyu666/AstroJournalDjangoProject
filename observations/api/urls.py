from django.urls import path

from observations.api.views import ObservationLogListAPIView

app_name = 'observations_api'

urlpatterns = [
    path('', ObservationLogListAPIView.as_view(), name='observation_list')
]