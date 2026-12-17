"""Job input validation (BR4.2) and the job shapes returned by the API."""

import unicodedata

from rest_framework import serializers

from core.serializers import ApiModelSerializer
from jobs.models import Job
from jobs.rules import CLOSED_REASONS

SALARY_ORDER_MESSAGE = "The minimum salary cannot be above the maximum salary."
# Stored in NFC so the public keyword search compares like with like (NFR4, BR3.1).
TEXT_FIELDS = ("title", "description", "department", "location")


class JobSerializer(ApiModelSerializer):
    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "description",
            "department",
            "location",
            "employment_type",
            "salary_min",
            "salary_max",
            "openings",
            "deadline",
            "status",
            "published_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "published_at", "created_at", "updated_at"]
        extra_kwargs = {"openings": {"min_value": 1}}

    def validate(self, attrs):
        # On an edit the other bound may be the stored one.
        salary_min = attrs.get("salary_min", getattr(self.instance, "salary_min", None))
        salary_max = attrs.get("salary_max", getattr(self.instance, "salary_max", None))
        if salary_min is not None and salary_max is not None and salary_min > salary_max:
            raise serializers.ValidationError({"salary_min": [SALARY_ORDER_MESSAGE]})
        for name in TEXT_FIELDS:
            if name in attrs:
                attrs[name] = unicodedata.normalize("NFC", attrs[name])
        return attrs


class JobPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = JobSerializer(many=True)


class PublicJobSerializer(ApiModelSerializer):
    """What job seekers see: no internal status or timestamps, but the open state in words."""

    is_open = serializers.BooleanField(read_only=True)
    closed_reason = serializers.ChoiceField(choices=CLOSED_REASONS, allow_null=True, read_only=True)

    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "description",
            "department",
            "location",
            "employment_type",
            "salary_min",
            "salary_max",
            "openings",
            "deadline",
            "published_at",
            "is_open",
            "closed_reason",
        ]
        read_only_fields = fields


class PublicJobPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = PublicJobSerializer(many=True)


class ReopenSerializer(serializers.Serializer):
    deadline = serializers.DateField(
        error_messages={
            "required": "Choose the new deadline.",
            "null": "Choose the new deadline.",
            "invalid": "Enter the deadline as a date (YYYY-MM-DD).",
        }
    )
    openings = serializers.IntegerField(
        required=False,
        allow_null=True,
        error_messages={"invalid": "Enter a whole number."},
    )
