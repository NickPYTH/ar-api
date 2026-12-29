from django.db import models

from api.models.answer import Answer


class Question(models.Model):
    SINGLE = 'single'
    MULTIPLE = 'multiple'
    TYPE_CHOICES = (
        (SINGLE, 'Один ответ'),
        (MULTIPLE, 'Несколько ответов'),
    )

    title = models.CharField(max_length=200, verbose_name="Заголовок")
    description = models.CharField(max_length=250, verbose_name="Описание")
    answers = models.ManyToManyField(Answer, verbose_name="Ответы")
    points = models.IntegerField(verbose_name="Кол-во очков за ответ", default=10)
    question_type = models.CharField(
        max_length=16,
        choices=TYPE_CHOICES,
        default=SINGLE,
        verbose_name="Тип вопроса",
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Вопрос для теста'
        verbose_name_plural = '4 Вопросы для тестов'
