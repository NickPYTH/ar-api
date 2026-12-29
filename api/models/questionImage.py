from django.db import models

from api.models.question import Question


class QuestionImage(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="Вопрос",
    )
    name = models.CharField(max_length=100, verbose_name="Наименование")
    image = models.ImageField(upload_to='question_images')
    order = models.IntegerField(default=0, verbose_name="Порядок")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Иллюстрация вопроса'
        verbose_name_plural = 'Иллюстрации вопросов'
        ordering = ['order', 'id']
