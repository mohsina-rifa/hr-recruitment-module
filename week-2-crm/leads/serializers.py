"""Request and response shapes for the lead endpoints (contract schemas).

Runtime validation stays in leads/rules.py and leads/services.py, which own the 422 rules.
`owner_name` is a read-only addition to the contract's Lead schema (BR2.7).
"""

from rest_framework import serializers


class LeadInSerializer(serializers.Serializer):
    name = serializers.CharField(min_length=1, max_length=200)
    assignee = serializers.IntegerField(help_text="Salesperson who owns the lead.")


class ReassignInSerializer(serializers.Serializer):
    assignee = serializers.IntegerField()


class LeadSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    owner_id = serializers.IntegerField()
    owner_name = serializers.CharField(source="owner.full_name", read_only=True)
    created_at = serializers.DateTimeField()


class LeadPageSerializer(serializers.Serializer):
    count = serializers.IntegerField(min_value=0)
    page = serializers.IntegerField(min_value=1)
    page_size = serializers.IntegerField()
    results = LeadSerializer(many=True)


class SalespersonSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField()
