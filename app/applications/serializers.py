"""API shapes for applying: the three fields in, the new application's id and step out."""

from rest_framework import serializers

from applications import rules
from applications.cv import CheckedCv, detect_cv_type
from applications.models import Application
from core.errors import Invalid
from core.serializers import ApiModelSerializer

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
