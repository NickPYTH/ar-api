from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from api.helpers import award_achievements, ensure_profile
from api.models.theory import Theory
from api.models.theory_student import TheoryStudent
from api.serializers.theory_studentSerializer import TheoryStudentSerializer


class TheoryAndStudentViewSet(viewsets.ModelViewSet):
    queryset = TheoryStudent.objects.all()
    serializer_class = TheoryStudentSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        data = request.data
        theory_id = data.get('theoryId')
        theory = Theory.objects.get(id=theory_id)
        student = ensure_profile(request.user)
        if len(TheoryStudent.objects.filter(student=student, theory=theory)) == 0:
            TheoryStudent.objects.create(theory=theory, student=student).save()
        award_achievements(request.user)
        return Response('Created', status=status.HTTP_201_CREATED)
