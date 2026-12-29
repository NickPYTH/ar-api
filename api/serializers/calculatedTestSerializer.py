from rest_framework import serializers

from api.models.calculatedTest import CalculatedTest
from api.serializers.testSerializer import TestSerializer
from api.serializers.testUserQuestionAnswerSerializer import TestUserQuestionAnswerSerializer
from api.serializers.userSerializer import UserSerializer


class CalculatedTestSerializer(serializers.HyperlinkedModelSerializer):
    test = TestSerializer()
    user = UserSerializer()
    test_user_question_answer_list = TestUserQuestionAnswerSerializer(many=True, read_only=True)
    student_groups = serializers.SerializerMethodField()
    is_passed = serializers.SerializerMethodField()
    percent = serializers.SerializerMethodField()

    class Meta:
        model = CalculatedTest
        fields = (
            'id', 'user', 'test', 'test_user_question_answer_list',
            'max_points', 'user_points', 'time', 'student_groups',
            'is_passed', 'percent',
        )

    def get_student_groups(self, obj):
        from api.models.profile import Profile
        from api.models.studentGroup import StudentGroup
        profile = Profile.objects.filter(user=obj.user).first()
        if not profile:
            return []
        return [
            {'id': group.id, 'name': group.name}
            for group in StudentGroup.objects.filter(students=profile)
        ]

    def get_is_passed(self, obj):
        if not obj.max_points:
            return False
        return obj.test.pass_line <= (float(obj.user_points) / float(obj.max_points))

    def get_percent(self, obj):
        if not obj.max_points:
            return 0
        return round(100.0 * float(obj.user_points) / float(obj.max_points), 1)
