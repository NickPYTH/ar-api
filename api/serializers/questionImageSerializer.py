from rest_framework import serializers

from api.models.questionImage import QuestionImage


class QuestionImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionImage
        fields = ('id', 'name', 'order')
