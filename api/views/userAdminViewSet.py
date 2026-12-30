from django.contrib.auth.models import User
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from api.helpers import ensure_profile, is_teacher
from api.serializers.userAdminSerializer import UserAdminSerializer


class IsTeacher(BasePermission):
    def has_permission(self, request, view):
        return is_teacher(request.user)


def _password_from_request(data):
    if 'password' not in data:
        return None
    password = data.get('password')
    if password is None or str(password) == '':
        return ''
    return str(password)


class UserAdminViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('id')
    serializer_class = UserAdminSerializer
    permission_classes = [IsAuthenticated, IsTeacher]
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        password = _password_from_request(request.data)
        if password is None or password == '':
            return Response({'password': ['Пароль не указан']}, status=status.HTTP_400_BAD_REQUEST)

        user = User(
            username=serializer.validated_data['username'],
            first_name=serializer.validated_data.get('first_name') or '',
            last_name=serializer.validated_data.get('last_name') or '',
            is_staff=bool(serializer.validated_data.get('is_staff', False)),
            is_active=bool(serializer.validated_data.get('is_active', True)),
        )
        user.set_password(password)
        user.save()
        ensure_profile(user)
        return Response(self.get_serializer(user).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        next_staff = serializer.validated_data.get('is_staff', user.is_staff)
        next_active = serializer.validated_data.get('is_active', user.is_active)
        if user.id == request.user.id and (not next_staff or not next_active):
            return Response(
                {'detail': 'Нельзя снять с себя роль преподавателя или отключить свою учетную запись'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.username = serializer.validated_data.get('username', user.username)
        user.first_name = serializer.validated_data.get('first_name', user.first_name)
        user.last_name = serializer.validated_data.get('last_name', user.last_name)
        user.is_staff = bool(next_staff)
        user.is_active = bool(next_active)

        password = _password_from_request(request.data)
        if password == '':
            return Response({'password': ['Пароль не указан']}, status=status.HTTP_400_BAD_REQUEST)
        if password:
            user.set_password(password)

        user.save()
        ensure_profile(user)
        return Response(self.get_serializer(user).data)

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

    @action(detail=True, methods=['post'], url_path='set_password')
    def set_password(self, request, pk=None):
        password = _password_from_request(request.data)
        if password is None or password == '':
            return Response({'password': ['Пароль не указан']}, status=status.HTTP_400_BAD_REQUEST)
        user = self.get_object()
        user.set_password(password)
        user.save()
        return Response({'detail': 'Пароль обновлен'})

    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user.id == request.user.id:
            return Response(
                {'detail': 'Нельзя деактивировать свою учетную запись'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = False
        user.save()
        return Response(self.get_serializer(user).data)
