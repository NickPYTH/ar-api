from django.contrib.auth.models import User, Group
from rest_framework import serializers

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ('id', 'name')

class UserSerializer(serializers.HyperlinkedModelSerializer):
    groups = GroupSerializer(many=True, read_only=True)
    student_groups = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'groups', 'student_groups')

    def get_student_groups(self, obj):
        from api.models.profile import Profile
        from api.models.studentGroup import StudentGroup
        profile = Profile.objects.filter(user=obj).first()
        if not profile:
            return []
        return [
            {'id': group.id, 'name': group.name}
            for group in StudentGroup.objects.filter(students=profile)
        ]
