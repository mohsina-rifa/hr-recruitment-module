"""The public job search: query validation (422 naming each bad field) and the filters.

Every value reaches the database as a bound parameter. The keyword goes to Django's
case-insensitive `contains` lookup, which already escapes `%`, `_` and `\\` on
PostgreSQL; escaping them here as well would double-escape and break a search for
"50%" (NFR5.9). Both the keyword and the stored job text are NFC-normalised, so a
Bangla word typed in a decomposed form still matches.
"""

import unicodedata
from dataclasses import dataclass
from datetime import datetime

import django_filters
from django.db.models import Q, QuerySet
from rest_framework import serializers

from core.errors import Invalid
from core.pagination import PageRequest, page_request
from jobs import selectors
from jobs.models import Job

NEWEST_FIRST = "-published_at"
KEYWORD_MAX = 100
SEARCH_FIELDS = (
    "q",
    "department",
    "location",
    "employment_type",
    "salary_min",
    "salary_max",
    "ordering",
)
PAGE_FIELDS = ("page", "page_size")
WHOLE_NUMBER_MESSAGES = {
    "invalid": "Enter a whole number.",
    "min_value": "Enter a whole number of 0 or more.",
}


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


class PublicJobQuerySerializer(serializers.Serializer):
    q = serializers.CharField(
        required=False,
        max_length=KEYWORD_MAX,
        error_messages={"max_length": f"Enter at most {KEYWORD_MAX} characters."},
    )
    department = serializers.CharField(required=False, max_length=100)
    location = serializers.CharField(required=False, max_length=100)
    employment_type = serializers.ChoiceField(
        choices=Job.EmploymentType.choices,
        required=False,
        error_messages={"invalid_choice": "Choose permanent or contract."},
    )
    salary_min = serializers.IntegerField(
        required=False, min_value=0, error_messages=WHOLE_NUMBER_MESSAGES
    )
    salary_max = serializers.IntegerField(
        required=False, min_value=0, error_messages=WHOLE_NUMBER_MESSAGES
    )
    ordering = serializers.ChoiceField(
        choices=[(NEWEST_FIRST, "Newest first")],
        required=False,
        error_messages={"invalid_choice": "Only newest first (-published_at) is offered."},
    )

    def validate(self, attrs):
        for name in ("q", "department", "location"):
            if name in attrs:
                attrs[name] = nfc(attrs[name])
        low, high = attrs.get("salary_min"), attrs.get("salary_max")
        if low is not None and high is not None and low > high:
            raise serializers.ValidationError(
                {"salary_min": ["The minimum salary cannot be above the maximum salary."]}
            )
        return attrs


class PublicJobFilter(django_filters.FilterSet):
    """Filters that combine with AND (BR3.1, BR3.3-BR3.5); the input is already validated."""

    q = django_filters.CharFilter(method="filter_keyword")
    department = django_filters.CharFilter(field_name="department", lookup_expr="iexact")
    location = django_filters.CharFilter(field_name="location", lookup_expr="iexact")
    employment_type = django_filters.ChoiceFilter(choices=Job.EmploymentType.choices)
    # Range overlap: a job is kept when its range reaches into the searched one.
    salary_min = django_filters.NumberFilter(field_name="salary_max", lookup_expr="gte")
    salary_max = django_filters.NumberFilter(field_name="salary_min", lookup_expr="lte")

    class Meta:
        model = Job
        fields = []

    def filter_keyword(self, queryset, name, value):
        return queryset.filter(Q(title__icontains=value) | Q(description__icontains=value))


@dataclass(frozen=True)
class PublicQuery:
    search: dict
    page: PageRequest


def _given(params, names) -> dict:
    # A GET form sends every field, empty ones as ""; those mean "not given".
    return {name: params.get(name) for name in names if str(params.get(name) or "").strip()}


def parse_public_query(params) -> PublicQuery:
    """Validate the whole query string at once, so a 422 names every bad field."""
    query = PublicJobQuerySerializer(data=_given(params, SEARCH_FIELDS))
    errors = {} if query.is_valid() else dict(query.errors)
    for name in PAGE_FIELDS:
        try:
            page_request({name: params.get(name)})
        except Invalid as exc:
            errors.update(exc.fields)
    if errors:
        raise serializers.ValidationError(errors)
    return PublicQuery(search=query.validated_data, page=page_request(params))


def search_public_jobs(now: datetime, search: dict) -> QuerySet[Job]:
    """Open jobs (BR2.1) narrowed by the validated search."""
    return PublicJobFilter(data=search, queryset=selectors.public_jobs(now)).qs
