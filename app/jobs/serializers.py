"""Job input validation (BR4.2) and the job shape returned by the API."""

from rest_framework import serializers

from core.serializers import ApiModelSerializer
from jobs.models import Job

SALARY_ORDER_MESSAGE = "The minimum salary cannot be above the maximum salary."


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
        return attrs


class JobPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = JobSerializer(many=True)
