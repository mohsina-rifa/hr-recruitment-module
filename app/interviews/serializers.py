"""API shapes for interviews: the schedule, reschedule, cancel and complete requests, the list
queries, and the interview and interviewer answers.

Every request is checked before any lock is taken (NFR1.11). Answers name the applicant and
the job, never an email, a phone or the applicant key (NFR5.27).
"""

from datetime import UTC

from django.utils import timezone
from rest_framework import serializers

from applications.serializers import MAX_ID, ActorSerializer, JobRefSerializer
from core.auth import INTERVIEWER
from core.pagination import page_errors
from core.serializers import ApiModelSerializer
from interviews import rules
from interviews.models import NOTE_MAX, REASON_MAX, Interview

STATUS_CHOICES = Interview.Status.choices
# Error messages never repeat the value that was sent (NFR6.7).
ID_ERRORS = {
    "invalid": "Enter a whole number.",
    "min_value": "Enter a number of 1 or more.",
    "max_value": "No record has that number.",
    "max_string_length": "Enter a whole number.",
}
TIME_ERRORS = {
    "invalid": "Enter a date and time, for example 2026-06-15T10:00+06:00.",
    "date": "Enter a date and a time, not only a date.",
    "naive": "Give the time with its offset, for example +06:00 for Dhaka.",
}


def _id_field(name: str, **options) -> serializers.IntegerField:
    messages = {**ID_ERRORS, "required": f"Choose the {name}.", "null": f"Choose the {name}."}
    return serializers.IntegerField(
        min_value=1, max_value=MAX_ID, error_messages=messages, **options
    )


class AwareDateTimeField(serializers.DateTimeField):
    """An instant with its offset, stored in UTC. A time without an offset could be Dhaka or
    UTC, six hours apart, so it is refused rather than guessed (NFR1.11, NFR2.5)."""

    def __init__(self, **options):
        super().__init__(error_messages=TIME_ERRORS, **options)

    def enforce_timezone(self, value):
        if timezone.is_naive(value):
            self.fail("naive")
        return value.astimezone(UTC)


class ScheduleSerializer(serializers.Serializer):
    application = _id_field("applicant")
    interviewer = _id_field("interviewer")
    starts_at = AwareDateTimeField()
    ends_at = AwareDateTimeField()


class RescheduleSerializer(serializers.Serializer):
    """Only what changes is sent; the service merges it over the stored values (BR3.5)."""

    interviewer = _id_field("interviewer", required=False)
    starts_at = AwareDateTimeField(required=False)
    ends_at = AwareDateTimeField(required=False)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError(rules.NOTHING_TO_CHANGE_MESSAGE)
        return attrs


class CancelSerializer(serializers.Serializer):
    """The reason is optional: missing, null and blank all mean none (BR3.3)."""

    reason = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, trim_whitespace=False
    )

    def validate(self, attrs):
        reason = rules.clean_text(attrs.get("reason"))
        if len(reason) > REASON_MAX:
            raise serializers.ValidationError({"reason": [rules.REASON_TOO_LONG_MESSAGE]})
        return {"reason": reason}


class CompleteSerializer(serializers.Serializer):
    note = serializers.CharField(
        allow_blank=True,
        trim_whitespace=False,
        error_messages={
            "required": rules.NOTE_REQUIRED_MESSAGE,
            "null": rules.NOTE_REQUIRED_MESSAGE,
            "invalid": "Enter the note as text.",
        },
    )

    def validate_note(self, value: str) -> str:
        note = rules.clean_text(value)
        if not note:
            raise serializers.ValidationError(rules.NOTE_REQUIRED_MESSAGE)
        if len(note) > NOTE_MAX:
            raise serializers.ValidationError(rules.NOTE_TOO_LONG_MESSAGE)
        return note


class InterviewQuerySerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        error_messages={"invalid_choice": "Choose Scheduled, Completed or Cancelled."},
    )
    interviewer = _id_field("interviewer", required=False)


def parse_interview_query(params) -> dict:
    """The recruiter list's filters and paging, checked together so one 422 names each bad
    field (BR6.1). An empty form field means "not given"."""
    given = {}
    for name in ("status", "interviewer"):
        if str(params.get(name) or "").strip():
            given[name] = params.get(name)
    query = InterviewQuerySerializer(data=given)
    problems = {**({} if query.is_valid() else query.errors), **page_errors(params)}
    if problems:
        raise serializers.ValidationError(problems)
    return dict(query.validated_data)


class UsersQuerySerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=[INTERVIEWER],
        error_messages={
            "required": "Ask for role=interviewer.",
            "invalid_choice": "Only role=interviewer can be listed.",
        },
    )


class InterviewerSerializer(ActorSerializer):
    """Id and name only, never the email (BR1.6)."""


class InterviewerListSerializer(serializers.Serializer):
    results = InterviewerSerializer(many=True)


class InterviewApplicantSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(source="full_name")
    job = JobRefSerializer()


class InterviewSerializer(ApiModelSerializer):
    application = InterviewApplicantSerializer(read_only=True)
    interviewer = InterviewerSerializer(read_only=True)

    class Meta:
        model = Interview
        fields = [
            "id",
            "application",
            "interviewer",
            "starts_at",
            "ends_at",
            "status",
            "note",
            "cancel_reason",
            "completed_at",
            "cancelled_at",
            "created_at",
        ]
        read_only_fields = fields


class InterviewPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = InterviewSerializer(many=True)
