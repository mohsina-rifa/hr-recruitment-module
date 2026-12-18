"""Serializer base for every API shape."""

from datetime import UTC

from django.db import models
from rest_framework import serializers

from core.pagination import page_errors


class UtcDateTimeField(serializers.DateTimeField):
    """Instants leave the API in UTC ("...Z"), whatever zone the pages display in."""

    def default_timezone(self):
        return UTC


class ApiModelSerializer(serializers.ModelSerializer):
    serializer_field_mapping = {
        **serializers.ModelSerializer.serializer_field_mapping,
        models.DateTimeField: UtcDateTimeField,
    }


def parse_filters(serializer_class, names, params) -> dict:
    """A staff list's filters and paging, checked together so one 422 names each bad field.
    An empty form field means "not given"."""
    given = {name: params.get(name) for name in names if str(params.get(name) or "").strip()}
    query = serializer_class(data=given)
    problems = {**({} if query.is_valid() else query.errors), **page_errors(params)}
    if problems:
        raise serializers.ValidationError(problems)
    return dict(query.validated_data)
