"""API shapes for applying (the three fields in, the new application's id and step out) and
for the pipeline (the applicants query, a move, an applicant row and a history entry)."""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from applications import rules
from applications.cv import CheckedCv, detect_cv_type
from applications.models import Application, PipelineEvent
from core.errors import Invalid
from core.pagination import page_errors
from core.schema import ErrorSerializer
from core.serializers import ApiModelSerializer

# The model's own choices, so the OpenAPI document names one step enum everywhere.
STEP_CHOICES = Application.Step.choices
SORTS = ("newest", "oldest")
QUERY_FIELDS = ("job", "step", "sort")
# Error messages never repeat the value that was sent (NFR6.7).
STEP_ERRORS = {
    "required": "Choose the step to move to.",
    "null": "Choose the step to move to.",
    "invalid_choice": "Choose one of the seven steps.",
}
VERSION_ERRORS = {
    "required": "Send the applicant's current version.",
    "null": "Send the applicant's current version.",
    "invalid": "Enter a whole number.",
    "min_value": "Enter a number of 1 or more.",
    "max_string_length": "Enter a whole number.",
}
JOB_FILTER_ERRORS = {
    "invalid": "Enter a whole number.",
    "min_value": "Enter a number of 1 or more.",
    "max_value": "No job has that number.",
    "max_string_length": "Enter a whole number.",
}
# The largest id the database can hold; a bigger number would fail inside the query.
MAX_ID = 2**63 - 1

NAME_ERRORS = {"required": rules.NAME_MESSAGE, "null": rules.NAME_MESSAGE}
EMAIL_ERRORS = {"required": rules.EMAIL_MESSAGE, "null": rules.EMAIL_MESSAGE}
CV_ERRORS = {
    "required": rules.CV_TYPE_MESSAGE,
    "null": rules.CV_TYPE_MESSAGE,
    "invalid": rules.CV_TYPE_MESSAGE,
    "no_name": rules.CV_TYPE_MESSAGE,
}


class ApplySerializer(serializers.Serializer):
    """Checks every field and reports each bad one in a single 422 (BR2.4, NFR1.7).

    Blank values and empty files are let through to the apply rules, so each case gets the
    message the form shows rather than a generic one. Any other field sent is ignored (BR2.3).
    """

    full_name = serializers.CharField(
        allow_blank=True, trim_whitespace=False, error_messages=NAME_ERRORS
    )
    email = serializers.CharField(
        allow_blank=True, trim_whitespace=False, error_messages=EMAIL_ERRORS
    )
    cv = serializers.FileField(allow_empty_file=True, use_url=False, error_messages=CV_ERRORS)

    def validate_full_name(self, value: str) -> str:
        name = rules.clean_full_name(value)
        if name is None:
            raise serializers.ValidationError(rules.NAME_MESSAGE)
        return name

    def validate_email(self, value: str) -> str:
        if not rules.valid_email(value):
            raise serializers.ValidationError(rules.EMAIL_MESSAGE)
        return value.strip()

    def validate_cv(self, value) -> CheckedCv:
        try:
            kind = detect_cv_type(value)
        except Invalid as exc:
            raise serializers.ValidationError(exc.fields["cv"]) from None
        return CheckedCv(file=value, kind=kind)


class ApplicationCreatedSerializer(ApiModelSerializer):
    class Meta:
        model = Application
        fields = ["id", "step", "created_at"]
        read_only_fields = fields


class ApplicantQuerySerializer(serializers.Serializer):
    job = serializers.IntegerField(
        required=False, min_value=1, max_value=MAX_ID, error_messages=JOB_FILTER_ERRORS
    )
    step = serializers.ChoiceField(
        choices=STEP_CHOICES,
        required=False,
        error_messages={"invalid_choice": "Choose one of the seven steps."},
    )
    sort = serializers.ChoiceField(
        choices=SORTS,
        required=False,
        error_messages={"invalid_choice": "Choose newest or oldest."},
    )


def parse_applicant_query(params) -> dict:
    """Validate the whole applicants query at once, so a 422 names every bad field (BR4.3).

    A GET form sends empty fields as ""; those mean "not given".
    """
    given = {name: params.get(name) for name in QUERY_FIELDS if str(params.get(name) or "").strip()}
    query = ApplicantQuerySerializer(data=given)
    errors = {} if query.is_valid() else dict(query.errors)
    errors.update(page_errors(params))
    if errors:
        raise serializers.ValidationError(errors)
    return dict(query.validated_data)


class MoveSerializer(serializers.Serializer):
    """Checks every move field before any lock is taken, reporting each bad one (BR1.3, BR1.5).

    Whether a reason is required depends on the current step, so the move checks that under
    its locks; here the reason is only cleaned and limited to 500 characters.
    """

    to_step = serializers.ChoiceField(choices=STEP_CHOICES, error_messages=STEP_ERRORS)
    version = serializers.IntegerField(min_value=1, error_messages=VERSION_ERRORS)
    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        trim_whitespace=False,
        error_messages={"invalid": "Enter the reason as text."},
    )

    def validate_reason(self, value: str | None) -> str:
        reason = rules.clean_reason(value)
        if len(reason) > rules.REASON_MAX:
            raise serializers.ValidationError(rules.REASON_TOO_LONG_MESSAGE)
        return reason


class MoveRequestSerializer(serializers.Serializer):
    """The move body as the OpenAPI document shows it; MoveSerializer does the checking."""

    to_step = serializers.ChoiceField(choices=STEP_CHOICES)
    version = serializers.IntegerField(min_value=1)
    reason = serializers.CharField(required=False, allow_blank=True, max_length=rules.REASON_MAX)


class AllowedMoveSerializer(serializers.Serializer):
    to_step = serializers.ChoiceField(choices=STEP_CHOICES)
    kind = serializers.ChoiceField(
        choices=(rules.FORWARD, rules.BACK, rules.REJECT, rules.WITHDRAW, rules.UNDO_REJECT)
    )
    reason_required = serializers.BooleanField()


class MoveConflictSerializer(ErrorSerializer):
    """The 409 body of a refused move: the shared error body plus what is allowed now."""

    current_step = serializers.ChoiceField(choices=STEP_CHOICES, required=False)
    allowed_moves = AllowedMoveSerializer(many=True, required=False)


class JobRefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()


class ApplicantRowSerializer(ApiModelSerializer):
    """One applicant as the recruiter screen lists it, with the moves allowed now (BR4.5)."""

    job = JobRefSerializer(read_only=True)
    # Empty ("") at every step but Rejected.
    rejected_from = serializers.ChoiceField(choices=STEP_CHOICES, allow_blank=True, read_only=True)
    allowed_moves = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            "id",
            "full_name",
            "job",
            "step",
            "rejected_from",
            "created_at",
            "version",
            "allowed_moves",
        ]
        read_only_fields = fields

    @extend_schema_field(AllowedMoveSerializer(many=True))
    def get_allowed_moves(self, application: Application) -> list[dict]:
        return rules.allowed_moves_list(application.step, application.rejected_from)


class StepCountsSerializer(serializers.Serializer):
    applied = serializers.IntegerField()
    screening = serializers.IntegerField()
    interview = serializers.IntegerField()
    offer = serializers.IntegerField()
    hired = serializers.IntegerField()
    rejected = serializers.IntegerField()
    withdrawn = serializers.IntegerField()


class ApplicantPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = ApplicantRowSerializer(many=True)
    counts = StepCountsSerializer()
    total = serializers.IntegerField()


class ActorSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(source="full_name")


class HistoryEntrySerializer(ApiModelSerializer):
    actor = ActorSerializer(read_only=True)

    class Meta:
        model = PipelineEvent
        fields = ["id", "actor", "from_step", "to_step", "reason", "created_at"]
        read_only_fields = fields


class HistoryPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField(max_value=100)
    results = HistoryEntrySerializer(many=True)
