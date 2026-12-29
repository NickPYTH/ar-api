from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.helpers import attempt_passed, attempt_ratio
from api.models.calculatedTest import CalculatedTest
from api.models.studentGroup import StudentGroup
from api.models.test import Test


BUCKETS = (
    ('0-20', 0, 20),
    ('21-40', 21, 40),
    ('41-60', 41, 60),
    ('61-80', 61, 80),
    ('81-100', 81, 100),
)


def best_attempts(attempts):
    best = {}
    for attempt in attempts:
        current = best.get(attempt.user_id)
        if current is None or attempt.user_points > current.user_points:
            best[attempt.user_id] = attempt
    return list(best.values())


class AnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        test_id = request.query_params.get('test_id')
        group_id = request.query_params.get('group_id')
        attempts = CalculatedTest.objects.select_related('user', 'test').all()
        if test_id:
            attempts = attempts.filter(test_id=test_id)
        if group_id:
            group = StudentGroup.objects.filter(id=group_id).first()
            user_ids = []
            if group:
                user_ids = list(group.students.values_list('user_id', flat=True))
            attempts = attempts.filter(user_id__in=user_ids)

        attempts = list(attempts)
        best = best_attempts(attempts)
        percents = [round(attempt_ratio(item) * 100, 1) for item in best]
        passed = [item for item in best if attempt_passed(item)]
        student_count = len(best)
        pass_rate = round(100.0 * len(passed) / student_count, 1) if student_count else 0
        average_score = round(sum(percents) / student_count, 1) if student_count else 0

        distribution = []
        for label, low, high in BUCKETS:
            count = 0
            for percent in percents:
                value = percent
                if high == 100:
                    if low <= value <= high:
                        count += 1
                elif low <= value <= high:
                    count += 1
            distribution.append({'bucket': label, 'count': count})

        ranking = []
        for attempt in sorted(best, key=lambda item: (-attempt_ratio(item), item.user.username)):
            ranking.append({
                'userId': attempt.user_id,
                'username': attempt.user.username,
                'bestPercent': round(attempt_ratio(attempt) * 100, 1),
                'userPoints': attempt.user_points,
                'maxPoints': attempt.max_points,
                'passed': attempt_passed(attempt),
                'attempts': len([item for item in attempts if item.user_id == attempt.user_id]),
            })

        group_comparison = []
        for group in StudentGroup.objects.all():
            group_attempts = [item for item in attempts if item.user_id in set(group.students.values_list('user_id', flat=True))]
            group_best = best_attempts(group_attempts)
            group_passed = [item for item in group_best if attempt_passed(item)]
            group_count = len(group_best)
            group_comparison.append({
                'id': group.id,
                'name': group.name,
                'students': group_count,
                'passRate': round(100.0 * len(group_passed) / group_count, 1) if group_count else 0,
                'averageScore': round(
                    sum(attempt_ratio(item) * 100 for item in group_best) / group_count, 1
                ) if group_count else 0,
            })

        tests = [{'id': test.id, 'title': test.title, 'pass_line': test.pass_line} for test in Test.objects.all()]
        groups = [{'id': group.id, 'name': group.name} for group in StudentGroup.objects.all()]
        return Response({
            'passRate': pass_rate,
            'averageScore': average_score,
            'attemptCount': len(attempts),
            'studentCount': student_count,
            'passedCount': len(passed),
            'scoreDistribution': distribution,
            'ranking': ranking,
            'groupComparison': group_comparison,
            'tests': tests,
            'groups': groups,
        })
