from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """Validates and creates a regular (non-admin) user."""

    password = serializers.CharField(
        write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        # create_user hashes the password; is_staff is never read from input.
        return User.objects.create_user(**validated_data)
class LoginSerializer(TokenObtainPairSerializer):
    """Adds the username and admin flag so the UI can show the right screens."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["username"] = self.user.username
        data["is_staff"] = self.user.is_staff
        return data