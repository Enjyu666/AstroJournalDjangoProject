from django.urls import path, include
from objects.api.views import CelestialObjectListAPIView, CelestialObjectRetrieveAPIView

app_name = 'objects_api'

urlpatterns = [
    path('objects/', include([
        path('', CelestialObjectListAPIView.as_view(), name='object_list'),
        path('<int:pk>/', CelestialObjectRetrieveAPIView.as_view(), name='object_detail'),
    ])),
]