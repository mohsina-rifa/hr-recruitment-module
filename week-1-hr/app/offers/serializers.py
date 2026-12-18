"""API shapes for offers: the create, expiry, response and withdraw requests, the Offers list
query, and the offer and clause answers.

Every request is checked before any lock is taken (NFR1.13). Answers name the applicant and the
job, never an email or a phone (NFR5.27). The status shown is the one every read applies: a
Sent offer past its cutoff reads as Expired (BR5.1), so the answer needs `now` in its context.
"""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from applications.rules import clean_reason
from applications.serializers import JOB_FILTER_ERRORS, MAX_ID, JobRefSerializer
from core.serializers import ApiModelSerializer, parse_filters
from offers import rules
from offers.models import REASON_MAX, Clause, Offer, OfferClause

STATUS_CHOICES = Offer.Status.choices
EXPIRY_ERRORS = {"invalid": "Enter the expiry date as a date, for example 2026-06-28."}
SALARY_ERRORS = {
    "required": "Enter the salary in BDT.",
    "null": "Enter the salary in BDT.",
    "invalid": "Enter the salary as a whole number of BDT.",
    "min_value": "Enter a salary of 0 BDT or more.",
    "max_value": "Enter a smaller salary.",
    "max_string_length": "Enter the salary as a whole number of BDT.",
}
RESPONSE_ERRORS = {
    "required": rules.RESPONSE_MESSAGE,
    "null": rules.RESPONSE_MESSAGE,
    "invalid_choice": rules.RESPONSE_MESSAGE,
}
REASON_ERRORS = {
    "required": rules.REASON_REQUIRED_MESSAGE,
    "invalid": "Enter the reason as text.",
}
# The largest salary the column holds; a bigger number would fail inside the INSERT.
MAX_SALARY = 2**31 - 1


def _expiry_field(required: bool) -> serializers.DateField:
    messages = {**EXPIRY_ERRORS, "required": "Send the new expiry date, or null."}
    return serializers.DateField(
        input_formats=["iso-8601"], allow_null=True, required=required, error_messages=messages
    )


class OfferCreateSerializer(serializers.Serializer):
    salary = serializers.IntegerField(
        min_value=0, max_value=MAX_SALARY, error_messages=SALARY_ERRORS
    )
    expires_on = _expiry_field(required=False)


class OfferChangeSerializer(serializers.Serializer):
    """Only a Draft's expiry date changes, and only it may be sent (BR3.1)."""

    expires_on = _expiry_field(required=True)

    def validate(self, attrs):
        others = sorted(set(self.initial_data) - {"expires_on"})
        if others:
            raise serializers.ValidationError(
                {name: [rules.ONLY_EXPIRY_MESSAGE] for name in others}
            )
        return attrs


class OfferResponseSerializer(serializers.Serializer):
    response = serializers.ChoiceField(choices=rules.RESPONSES, error_messages=RESPONSE_ERRORS)


class OfferWithdrawSerializer(serializers.Serializer):
    """A direct withdrawal needs a reason of 1 to 500 characters, NFC and trimmed (BR8.2)."""

    reason = serializers.CharField(
        allow_null=True, allow_blank=True, trim_whitespace=False, error_messages=REASON_ERRORS
    )

    def validate_reason(self, value: str | None) -> str:
        reason = clean_reason(value)
        if not reason:
            raise serializers.ValidationError(rules.REASON_REQUIRED_MESSAGE)
        if len(reason) > REASON_MAX:
            raise serializers.ValidationError(rules.REASON_TOO_LONG_MESSAGE)
        return reason


class OfferQuerySerializer(serializers.Serializer):
    job = serializers.IntegerField(
        required=False, min_value=1, max_value=MAX_ID, error_messages=JOB_FILTER_ERRORS
    )
    status = serializers.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        error_messages={"invalid_choice": "Choose one of the six offer statuses."},
    )


def parse_offer_query(params) -> dict:
    """The Offers list's filters and paging (W7)."""
    return parse_filters(OfferQuerySerializer, ("job", "status"), params)


class OfferApplicantSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(source="full_name")
    step = serializers.CharField()
    job = JobRefSerializer()


class OfferClauseSerializer(ApiModelSerializer):
    class Meta:
        model = OfferClause
        fields = ["id", "title", "body", "position"]
        read_only_fields = fields


class WarningSerializer(serializers.Serializer):
    field = serializers.ChoiceField(choices=("salary", "employment_type"))
    applied = serializers.CharField()
    now = serializers.CharField()


class OfferSerializer(ApiModelSerializer):
    application = OfferApplicantSerializer(read_only=True)
    status = serializers.SerializerMethodField()
    warnings = serializers.SerializerMethodField()
    clauses = OfferClauseSerializer(many=True, read_only=True)

    class Meta:
        model = Offer
        fields = [
            "id",
            "application",
            "salary",
            "employment_type",
            "status",
            "expires_on",
            "sent_at",
            "responded_at",
            "withdrawn_at",
            "snapshot_differs",
            "warnings",
            "clauses",
            "created_at",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.ChoiceField(choices=STATUS_CHOICES))
    def get_status(self, offer: Offer) -> str:
        return rules.status_on_read(offer, self.context["now"])

    @extend_schema_field(WarningSerializer(many=True))
    def get_warnings(self, offer: Offer) -> list[dict]:
        """Live: the application's snapshot against the job's terms now (AC6.2.4)."""
        return rules.snapshot_warnings(offer.application, offer.application.job)


class OfferPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = OfferSerializer(many=True)


class ClauseSerializer(ApiModelSerializer):
    class Meta:
        model = Clause
        fields = ["id", "group", "title", "body", "position"]
        read_only_fields = fields


class ClauseListSerializer(serializers.Serializer):
    results = ClauseSerializer(many=True)
