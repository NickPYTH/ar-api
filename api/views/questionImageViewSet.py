from django.http import FileResponse
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from api.models.questionImage import QuestionImage
from api.serializers.questionImageSerializer import QuestionImageSerializer


class QuestionImageViewSet(viewsets.ModelViewSet):
    queryset = QuestionImage.objects.all()
    serializer_class = QuestionImageSerializer
    permission_classes = [AllowAny]

    def retrieve(self, request, *args, **kwargs):
        image = QuestionImage.objects.get(name=kwargs.get("pk"))
        return FileResponse(image.image)
