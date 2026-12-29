import json

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from api.helpers import award_achievements, ensure_profile
from api.models.answer import Answer
from api.models.calculatedTest import CalculatedTest
from api.models.question import Question
from api.models.test_user_question_answer import TestUserQuestionAnswer
from api.models.test import Test
from api.serializers.calculatedTestSerializer import CalculatedTestSerializer


class CalculatedTestViewSet(viewsets.ModelViewSet):
    queryset = CalculatedTest.objects.all()
    serializer_class = CalculatedTestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CalculatedTest.objects.select_related('user', 'test').all()
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(user=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        user = self.request.user
        context['include_correct'] = bool(user and user.is_authenticated and user.is_staff)
        return context

    def create(self, request, *args, **kwargs):
        if not request.user or not request.user.is_authenticated:
            return Response({'detail': 'Требуется вход'}, status=status.HTTP_401_UNAUTHORIZED)
        ensure_profile(request.user)
        data = request.data
        test = CalculatedTest()
        test.test = Test.objects.get(id=data['test_id'])
        test.user = request.user
        test.save()

        raw_result = data.get('result') or '[]'
        if isinstance(raw_result, str):
            submitted = json.loads(raw_result)
        else:
            submitted = raw_result

        selected_by_question = {}
        for el in submitted:
            question_id = int(el.get('QuestionId'))
            answer_ids = el.get('AnswerIds')
            if answer_ids is None and el.get('AnswerId') is not None:
                answer_ids = [el.get('AnswerId')]
            selected_by_question.setdefault(question_id, [])
            for answer_id in answer_ids or []:
                selected_by_question[question_id].append(int(answer_id))

        question_answer_list = []
        max_points = 0
        user_points = 0
        for question in test.test.questions.all():
            max_points += question.points
            selected_ids = set(selected_by_question.get(question.id, []))
            correct_ids = set(question.answers.filter(isCorrect=True).values_list('id', flat=True))
            if question.question_type == Question.MULTIPLE:
                is_correct = selected_ids == correct_ids and len(correct_ids) > 0
            else:
                is_correct = len(selected_ids) == 1 and selected_ids == correct_ids
            if is_correct:
                user_points += question.points
            for answer_id in selected_ids:
                answer = Answer.objects.get(id=answer_id)
                question_answer = TestUserQuestionAnswer.objects.create(
                    user=test.user,
                    question=question,
                    answer=answer,
                )
                question_answer_list.append(question_answer)

        test.test_user_question_answer_list.set(question_answer_list)
        test.max_points = max_points
        test.user_points = user_points
        test.save()
        is_passed = False
        if max_points:
            is_passed = test.test.pass_line <= (float(user_points) / float(max_points))
        award_achievements(request.user)
        return Response(
            {"isPassed": is_passed, "maxPoints": max_points, "userPoints": user_points},
            status=201,
        )
