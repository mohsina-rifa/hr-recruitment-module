"""Response shapes for the team endpoint (functional-spec.md section 3)."""

from rest_framework import serializers


class TeamWeekSerializer(serializers.Serializer):
    start = serializers.CharField(help_text="Sunday 00:00 Dhaka, with its +06:00 offset.")
    end = serializers.CharField(help_text="The following Sunday 00:00 Dhaka.")


class TeamRowSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    name = serializers.CharField()
    overdue = serializers.IntegerField(help_text="PLANNED rows dated before today in Dhaka.")
    done_this_week = serializers.IntegerField(help_text="DONE rows completed in the week window.")


class TeamPageSerializer(serializers.Serializer):
    dhaka_today = serializers.CharField(help_text="The Dhaka calendar date, YYYY-MM-DD.")
    week = TeamWeekSerializer()
    page = serializers.IntegerField()
    page_size = serializers.IntegerField()
    results = TeamRowSerializer(many=True)
