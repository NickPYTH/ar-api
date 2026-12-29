from rest_framework import serializers

from api.models.question import Question
from api.serializers.answerSerializer import AnswerSerializer
from api.serializers.questionImageSerializer import QuestionImageSerializer


class QuestionSerializer(serializers.HyperlinkedModelSerializer):
    answers = AnswerSerializer(many=True)
    images = QuestionImageSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ('id', 'title', 'description', 'answers', 'points', 'question_type', 'images')
