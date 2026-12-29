import base64

from django.core.files.base import ContentFile
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from api.helpers import ensure_profile
from api.models.answer import Answer
from api.models.course import Course
from api.models.question import Question
from api.models.questionImage import QuestionImage
from api.models.test import Test
from api.serializers.testSerializer import TestSerializer


class TestViewSet(viewsets.ModelViewSet):
    queryset = Test.objects.all()
    serializer_class = TestSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        user = self.request.user
        context['include_correct'] = bool(user and user.is_authenticated and user.is_staff)
        return context

    def create(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'detail': 'Недостаточно прав'}, status=status.HTTP_403_FORBIDDEN)
        test = self._save_test(request.data)
        return Response(self.get_serializer(test).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'detail': 'Недостаточно прав'}, status=status.HTTP_403_FORBIDDEN)
        test = self.get_object()
        test = self._save_test(request.data, test)
        return Response(self.get_serializer(test).data)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({'detail': 'Недостаточно прав'}, status=status.HTTP_403_FORBIDDEN)
        test = self.get_object()
        for course in Course.objects.filter(tests=test):
            course.tests.remove(test)
        test.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _save_test(self, data, test=None):
        author = ensure_profile(self.request.user)
        if test is None:
            test = Test(author=author)
        test.title = data.get('title') or test.title or 'Новый тест'
        test.description = data.get('description') or ''
        if data.get('pass_line') is not None:
            test.pass_line = float(data.get('pass_line'))
        if data.get('time') is not None:
            test.time = int(data.get('time'))
        if data.get('order') is not None:
            test.order = int(data.get('order'))
        test.author = author
        test.save()

        questions_data = data.get('questions')
        if questions_data is not None:
            kept_questions = []
            for question_data in questions_data:
                question = None
                question_id = question_data.get('id')
                if question_id:
                    question = Question.objects.filter(id=question_id).first()
                if question is None:
                    question = Question()
                question.title = question_data.get('title') or 'Вопрос'
                question.description = question_data.get('description') or ''
                question.points = int(question_data.get('points') or 10)
                question.question_type = question_data.get('question_type') or Question.SINGLE
                question.save()

                kept_answers = []
                for answer_data in question_data.get('answers') or []:
                    answer = None
                    answer_id = answer_data.get('id')
                    if answer_id:
                        answer = Answer.objects.filter(id=answer_id).first()
                    if answer is None:
                        answer = Answer()
                    answer.text = answer_data.get('text') or ''
                    answer.isCorrect = bool(answer_data.get('isCorrect'))
                    answer.save()
                    kept_answers.append(answer)
                question.answers.set(kept_answers)

                images_data = question_data.get('images')
                if images_data is not None:
                    kept_images = []
                    for index, image_data in enumerate(images_data):
                        image = self._save_question_image(question, image_data, index)
                        if image:
                            kept_images.append(image)
                    QuestionImage.objects.filter(question=question).exclude(
                        id__in=[item.id for item in kept_images]
                    ).delete()
                kept_questions.append(question)
            test.questions.set(kept_questions)

        course_id = data.get('courseId')
        if course_id:
            course = Course.objects.get(id=course_id)
            course.tests.add(test)
            if data.get('order') is None:
                test.order = course.tests.count() - 1
                test.save()
        return test

    def _save_question_image(self, question, image_data, index):
        if isinstance(image_data, str):
            name = image_data
            text = image_data
        else:
            name = image_data.get('name')
            text = image_data.get('text') or image_data.get('image') or ''
        if name and str(name).startswith('qimage_'):
            image = QuestionImage.objects.filter(name=name).first()
            if image:
                image.question = question
                image.order = index
                image.save()
                return image
        if text and 'base64,' in str(text):
            image = QuestionImage.objects.create(question=question, name='tmp', order=index)
            fmt, imgstr = str(text).split(';base64,')
            ext = fmt.split('/')[-1]
            image.image = ContentFile(base64.b64decode(imgstr), name='temp.' + ext)
            image.save()
            image.name = 'qimage_' + str(image.id)
            image.save()
            return image
        return None
