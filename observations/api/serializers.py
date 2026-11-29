from rest_framework import serializers

from observations.models import ObservationLog


class ObservationLogSerializer(serializers.ModelSerializer):

    celestial_object_name = serializers.StringRelatedField(
        source='celestial_object',
        read_only=True
    )
    equipment_names = serializers.StringRelatedField(
        source='equipment',
        read_only=True,
        many=True
    )

    class Meta:
        model = ObservationLog
        fields = [
            'id',
            'celestial_object',
            'celestial_object_name',
            'date_observed',
            'location',
            'equipment',
            'equipment_names',
            'notes',
            'rating',
            'created_at',
        ]