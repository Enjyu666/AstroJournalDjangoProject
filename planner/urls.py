from django.urls import path
from planner import views

app_name = 'planner'

urlpatterns = [
    path('', views.calendar_view, name='calendar'),
    path('add/<int:year>/<int:month>/<int:day>/', views.create_target, name='create_target'),
    path('edit/<int:pk>', views.ObservationTargetEditView.as_view(), name='edit_target'),
    path('delete/<int:pk>/', views.ObservationTargetDeleteView.as_view(), name='delete_target')
]