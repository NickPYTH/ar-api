from rest_framework import serializers

from api.models.answer import Answer


class AnswerSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Answer
        fields = ('id', 'text', 'isCorrect')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not self.context.get('include_correct'):
            data.pop('isCorrect', None)
        return data
