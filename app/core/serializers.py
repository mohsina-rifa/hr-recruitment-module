"""Serializer base for every API shape."""

from datetime import UTC

from django.db import models
from rest_framework import serializers


class UtcDateTimeField(serializers.DateTimeField):
    """Instants leave the API in UTC ("...Z"), whatever zone the pages display in."""

    def default_timezone(self):
        return UTC


class ApiModelSerializer(serializers.ModelSerializer):
    serializer_field_mapping = {
        **serializers.ModelSerializer.serializer_field_mapping,
        models.DateTimeField: UtcDateTimeField,
    }
