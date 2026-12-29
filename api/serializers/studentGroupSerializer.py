from rest_framework import serializers

from api.models.studentGroup import StudentGroup


class StudentGroupSerializer(serializers.ModelSerializer):
    student_ids = serializers.SerializerMethodField()
    student_names = serializers.SerializerMethodField()

    class Meta:
        model = StudentGroup
        fields = ('id', 'name', 'student_ids', 'student_names')

    def get_student_ids(self, obj):
        return list(obj.students.values_list('id', flat=True))

    def get_student_names(self, obj):
        return [profile.user.username for profile in obj.students.select_related('user')]
