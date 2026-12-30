from django.contrib.auth.models import User
from rest_framework import serializers


class UserAdminSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'first_name',
            'last_name',
            'name',
            'is_staff',
            'is_active',
            'password',
        )
        extra_kwargs = {
            'username': {'required': True},
            'first_name': {'required': False, 'allow_blank': True},
            'last_name': {'required': False, 'allow_blank': True},
        }

    def get_name(self, obj):
        full_name = ' '.join(part for part in (obj.first_name, obj.last_name) if part).strip()
        return full_name or obj.username

    def validate_username(self, value):
        username = (value or '').strip()
        if not username:
            raise serializers.ValidationError('Логин не указан')
        queryset = User.objects.filter(username=username)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('Пользователь с таким логином уже есть')
        return username

    def validate_password(self, value):
        if value is None:
            return value
        if str(value) == '':
            raise serializers.ValidationError('Пароль не указан')
        return str(value)
