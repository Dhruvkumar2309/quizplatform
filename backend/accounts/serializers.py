from django.contrib.auth import authenticate
from rest_framework import serializers

from django.contrib.auth.models import User

from .models import StudentProfile


class UserSerializer(serializers.ModelSerializer):
    enrollment_id = serializers.CharField(source='student_profile.enrollment_id', read_only=True)
    semester = serializers.IntegerField(source='student_profile.semester', read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'enrollment_id', 'semester', 'is_staff', 'date_joined')
        read_only_fields = ('id', 'username', 'is_staff', 'date_joined')


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    enrollment_id = serializers.CharField(required=False, allow_blank=True)
    semester = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ('email', 'password', 'first_name', 'last_name', 'enrollment_id', 'semester')

    def validate_email(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value

    def create(self, validated_data):
        enrollment_id = validated_data.pop('enrollment_id', '')
        semester = validated_data.pop('semester', None)
        email = validated_data['email']
        user = User.objects.create_user(username=email, **validated_data)
        StudentProfile.objects.create(user=user, enrollment_id=enrollment_id, semester=semester)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs['email'], password=attrs['password'])
        if not user:
            raise serializers.ValidationError('Invalid email or password.')
        if not user.is_active:
            raise serializers.ValidationError('This account is inactive.')
        attrs['user'] = user
        return attrs
