from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from api.helpers import ensure_profile
from api.models.profile import Profile
from api.models.studentGroup import StudentGroup
from api.serializers.studentGroupSerializer import StudentGroupSerializer
from django.contrib.auth.models import User


class StudentGroupViewSet(viewsets.ModelViewSet):
    queryset = StudentGroup.objects.all()
    serializer_class = StudentGroupSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        teacher = ensure_profile(request.user)
        group = StudentGroup.objects.create(
            name=request.data.get('name') or 'Новая группа',
            teacher=teacher,
        )
        self._set_students(group, request.data.get('usernames') or request.data.get('student_ids'))
        return Response(StudentGroupSerializer(group).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        group = self.get_object()
        if request.data.get('name'):
            group.name = request.data.get('name')
            group.save()
        if 'usernames' in request.data or 'student_ids' in request.data:
            self._set_students(group, request.data.get('usernames') or request.data.get('student_ids'))
        return Response(StudentGroupSerializer(group).data)

    def _set_students(self, group, values):
        if values is None:
            return
        profiles = []
        for value in values:
            if isinstance(value, int) or (isinstance(value, str) and str(value).isdigit()):
                profile = Profile.objects.filter(id=int(value)).first()
            else:
                user = User.objects.filter(username=value).first()
                profile = Profile.objects.filter(user=user).first() if user else None
            if profile:
                profiles.append(profile)
        group.students.set(profiles)
