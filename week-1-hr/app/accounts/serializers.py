from rest_framework import serializers

from accounts.models import User
from core.serializers import ApiModelSerializer


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(max_length=254)
    password = serializers.CharField(max_length=128, trim_whitespace=False)


class UserSerializer(ApiModelSerializer):
    class Meta:
        model = User
        fields = ["id", "full_name", "role"]


class SignedInSerializer(UserSerializer):
    redirect = serializers.CharField(help_text="Where this role's screen is")

    class Meta(UserSerializer.Meta):
        fields = [*UserSerializer.Meta.fields, "redirect"]
