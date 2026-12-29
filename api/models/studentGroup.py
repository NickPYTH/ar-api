from django.db import models

from api.models.profile import Profile


class StudentGroup(models.Model):
    name = models.CharField(max_length=100, default="Группа", verbose_name="Название")
    teacher = models.ForeignKey(Profile, related_name='teacher', on_delete=models.CASCADE, verbose_name="Преподаватель")
    students = models.ManyToManyField(Profile, related_name='students', verbose_name="Студенты")

    def __str__(self):
        return self.name or ("Учебная группа №" + str(self.id))

    class Meta:
        verbose_name = 'Учебный группы'
        verbose_name_plural = 'Учебные группы'
