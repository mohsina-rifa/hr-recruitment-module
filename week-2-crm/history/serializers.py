"""Response shapes for the history endpoint (functional-spec.md section 4)."""

from rest_framework import serializers


class HistoryFactsSerializer(serializers.Serializer):
    """The facts of one entry. Only the keys for its event type are present (BR5.9)."""

    owner = serializers.CharField(required=False)
    from_owner = serializers.CharField(required=False)
    to_owner = serializers.CharField(required=False)
    kind = serializers.CharField(required=False)
    time = serializers.CharField(required=False)
    from_time = serializers.CharField(required=False)
    to_time = serializers.CharField(required=False)
    outcome = serializers.CharField(required=False)
    reason = serializers.CharField(required=False)


class HistoryEntrySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    event_type = serializers.CharField()
    actor_name = serializers.CharField()
    occurred_dhaka = serializers.CharField(help_text="Dhaka time, labelled 'Dhaka time'.")
    facts = HistoryFactsSerializer()


class HistoryPageSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField()
    results = HistoryEntrySerializer(many=True)
