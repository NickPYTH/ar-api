from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from api.helpers import attempt_passed, award_achievements
from api.models.calculatedTest import CalculatedTest
from api.models.profile import Profile
from api.serializers.achievementSerializer import AchievementSerializer
from api.serializers.profileSerializer import ProfileSerializer
from api.serializers.userSerializer import UserSerializer


class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        return Response(self._profile_payload(request.user), status=200)

    @action(detail=False, methods=['get'], url_path='me')
    def me(self, request):
        return Response(self._profile_payload(request.user), status=200)

    def _profile_payload(self, user):
        profile = award_achievements(user)
        user_serialized = UserSerializer(user)
        response = dict(user_serialized.data)
        attempts = list(CalculatedTest.objects.filter(user=user).select_related('test'))
        best_by_test = {}
        for attempt in attempts:
            current = best_by_test.get(attempt.test_id)
            if current is None or attempt.user_points > current.user_points:
                best_by_test[attempt.test_id] = attempt
        best_attempts = list(best_by_test.values())
        good = len([item for item in best_attempts if attempt_passed(item)])
        bad = len(best_attempts) - good
        percents = []
        for item in best_attempts:
            if item.max_points:
                percents.append(100.0 * float(item.user_points) / float(item.max_points))
        response['id'] = profile.id
        response['goodTests'] = good
        response['badTests'] = bad
        response['testsTaken'] = len(best_attempts)
        response['attemptsCount'] = len(attempts)
        response['averageScore'] = round(sum(percents) / len(percents), 1) if percents else 0
        response['achievements'] = AchievementSerializer(
            profile.achievements.all(), many=True, context={'request': self.request}
        ).data
        response['level'] = profile.level
        return response
