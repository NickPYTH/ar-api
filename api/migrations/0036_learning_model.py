from django.db import migrations, models
import django.db.models.deletion


def seed_achievements(apps, schema_editor):
    Achievement = apps.get_model('api', 'Achievement')
    defaults = (
        ('first_test', 'Первый тест', 'Пройден первый тест'),
        ('first_pass', 'Первая сдача', 'Тест сдан с проходным баллом'),
        ('five_passes', 'Пять сдач', 'Сдано пять тестов'),
        ('perfect_score', 'На отлично', 'Тест пройден на максимальный балл'),
        ('theory_reader', 'Читатель', 'Прочитана первая статья'),
    )
    for code, title, description in defaults:
        Achievement.objects.get_or_create(
            code=code,
            defaults={'title': title, 'description': description},
        )


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0035_auto_20240626_1120'),
    ]

    operations = [
        migrations.AddField(
            model_name='question',
            name='question_type',
            field=models.CharField(
                choices=[('single', 'Один ответ'), ('multiple', 'Несколько ответов')],
                default='single',
                max_length=16,
                verbose_name='Тип вопроса',
            ),
        ),
        migrations.AddField(
            model_name='studentgroup',
            name='name',
            field=models.CharField(default='Группа', max_length=100, verbose_name='Название'),
        ),
        migrations.AddField(
            model_name='achievement',
            name='code',
            field=models.CharField(default='', max_length=50, verbose_name='Код'),
        ),
        migrations.CreateModel(
            name='QuestionImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, verbose_name='Наименование')),
                ('image', models.ImageField(upload_to='question_images')),
                ('order', models.IntegerField(default=0, verbose_name='Порядок')),
                ('question', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='images',
                    to='api.question',
                    verbose_name='Вопрос',
                )),
            ],
            options={
                'verbose_name': 'Иллюстрация вопроса',
                'verbose_name_plural': 'Иллюстрации вопросов',
                'ordering': ['order', 'id'],
            },
        ),
        migrations.RunPython(seed_achievements, migrations.RunPython.noop),
    ]
