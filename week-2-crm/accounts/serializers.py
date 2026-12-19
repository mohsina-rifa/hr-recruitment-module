"""Request and response shapes for the login and logout endpoints (OpenAPI only).

Runtime validation stays in accounts/views.py, which owns the 401 and 422 rules.
"""

from rest_framework import serializers

from accounts.models import Role


class LoginRequestSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=254)
    password = serializers.CharField(max_length=1024, write_only=True)


class LoginResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField()
    role = serializers.ChoiceField(choices=Role.choices)


class ErrorDetailSerializer(serializers.Serializer):
    code = serializers.CharField()
    message = serializers.CharField()
    fields = serializers.DictField(child=serializers.CharField(), required=False)


class ErrorResponseSerializer(serializers.Serializer):
    error = ErrorDetailSerializer()
