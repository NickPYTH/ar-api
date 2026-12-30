from api.models.achievement import Achievement
from api.models.calculatedTest import CalculatedTest
from api.models.profile import Profile
from api.models.theory_student import TheoryStudent


DEFAULT_ACHIEVEMENTS = (
    ('first_test', 'Первый тест', 'Пройден первый тест'),
    ('first_pass', 'Первая сдача', 'Тест сдан с проходным баллом'),
    ('five_passes', 'Пять сдач', 'Сдано пять тестов'),
    ('perfect_score', 'На отлично', 'Тест пройден на максимальный балл'),
    ('theory_reader', 'Читатель', 'Прочитана первая статья'),
)


def ensure_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


def is_teacher(user):
    return bool(user and user.is_authenticated and user.is_staff)


def ensure_default_achievements():
    for code, title, description in DEFAULT_ACHIEVEMENTS:
        Achievement.objects.get_or_create(
            code=code,
            defaults={'title': title, 'description': description},
        )


def attempt_ratio(attempt):
    if not attempt or not attempt.max_points:
        return 0.0
    return float(attempt.user_points) / float(attempt.max_points)


def attempt_passed(attempt):
    if not attempt:
        return False
    return attempt.test.pass_line <= attempt_ratio(attempt)


def award_achievements(user):
    ensure_default_achievements()
    profile = ensure_profile(user)
    attempts = list(CalculatedTest.objects.filter(user=user).select_related('test'))
    passed_tests = set()
    perfect = False
    for attempt in attempts:
        if attempt_passed(attempt):
            passed_tests.add(attempt.test_id)
        if attempt.max_points and attempt.user_points >= attempt.max_points:
            perfect = True

    codes = []
    if attempts:
        codes.append('first_test')
    if passed_tests:
        codes.append('first_pass')
    if len(passed_tests) >= 5:
        codes.append('five_passes')
    if perfect:
        codes.append('perfect_score')
    if TheoryStudent.objects.filter(student=profile).exists():
        codes.append('theory_reader')

    for code in codes:
        achievement = Achievement.objects.filter(code=code).first()
        if achievement:
            profile.achievements.add(achievement)
    return profile
