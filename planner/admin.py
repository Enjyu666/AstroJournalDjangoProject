from django.contrib import admin

from planner.models import ObservationTarget



@admin.register(ObservationTarget)
class ObservationTargetAdmin(admin.ModelAdmin):
    ...