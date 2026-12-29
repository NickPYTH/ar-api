from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from api.models.question import Question
from api.serializers.questionSerializers import QuestionSerializer


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        user = self.request.user
        context['include_correct'] = bool(user and user.is_authenticated and user.is_staff)
        return context
