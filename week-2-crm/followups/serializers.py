"""Request and response shapes for the follow-up endpoints (contract C3).

Runtime validation stays in followups/rules.py and followups/services.py, which own the 422
rules. These classes document the shapes and render the response.
"""

from rest_framework import serializers

from domain_shared.time_core import dhaka_wall_clock
from followups.models import NOTE_MAX_LENGTH, FollowUpKind


class FollowUpInSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=FollowUpKind.choices)
    scheduled_date = serializers.DateField(help_text="Dhaka calendar date, YYYY-MM-DD.")
    start_time = serializers.TimeField(help_text="Dhaka time, HH:MM or HH:MM:SS.")
    note = serializers.CharField(min_length=1, max_length=NOTE_MAX_LENGTH)


class FollowUpDoneSerializer(serializers.Serializer):
    outcome = serializers.CharField(min_length=1, max_length=NOTE_MAX_LENGTH)


class FollowUpCancelSerializer(serializers.Serializer):
    reason = serializers.CharField(min_length=1, max_length=NOTE_MAX_LENGTH)


class FollowUpRescheduleSerializer(serializers.Serializer):
    scheduled_date = serializers.DateField()
    start_time = serializers.TimeField()


class FollowUpSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    lead_id = serializers.IntegerField()
    owner_id = serializers.IntegerField()
    owner_name = serializers.SerializerMethodField()
    kind = serializers.CharField()
    status = serializers.CharField()
    scheduled_at = serializers.DateTimeField()
    scheduled_at_dhaka = serializers.SerializerMethodField()
    note = serializers.CharField()
    outcome = serializers.SerializerMethodField()
    reason = serializers.SerializerMethodField()
    completed_at = serializers.DateTimeField(allow_null=True)

    def get_scheduled_at_dhaka(self, obj) -> str:
        return dhaka_wall_clock(obj.scheduled_at)

    def get_owner_name(self, obj) -> str:
        # The owner at the time of the read: a Done or Cancelled row keeps its owner (BR3.13).
        return obj.owner.full_name

    def get_outcome(self, obj) -> str | None:
        return obj.outcome or None

    def get_reason(self, obj) -> str | None:
        return obj.reason or None


class WorklistRowSerializer(FollowUpSerializer):
    """A worklist row: the follow-up plus its lead name and its Dhaka time (BR4.10)."""

    lead_name = serializers.SerializerMethodField()
    scheduled_dhaka = serializers.SerializerMethodField()

    def get_lead_name(self, obj) -> str:
        return obj.lead.name

    def get_scheduled_dhaka(self, obj) -> str:
        return dhaka_wall_clock(obj.scheduled_at)


class WorklistGroupSerializer(serializers.Serializer):
    results = WorklistRowSerializer(many=True)
    page = serializers.IntegerField(min_value=1)
    page_size = serializers.IntegerField()


class WorklistSerializer(serializers.Serializer):
    dhaka_today = serializers.DateField(help_text="The Dhaka calendar date used for the groups.")
    overdue = WorklistGroupSerializer()
    today = WorklistGroupSerializer()
    upcoming = WorklistGroupSerializer()


class FollowUpPageSerializer(serializers.Serializer):
    count = serializers.IntegerField(min_value=0)
    page = serializers.IntegerField(min_value=1)
    page_size = serializers.IntegerField()
    results = FollowUpSerializer(many=True)
