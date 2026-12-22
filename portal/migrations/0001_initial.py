import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name='Category', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(max_length=80, unique=True, verbose_name='Название')),
            ('icon', models.CharField(default='▤', max_length=12, verbose_name='Символ')),
        ], options={'verbose_name': 'Категория', 'verbose_name_plural': 'Категории', 'ordering': ['name']}),
        migrations.CreateModel(name='Article', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=180, verbose_name='Заголовок')),
            ('summary', models.CharField(max_length=350, verbose_name='Описание')),
            ('body', models.TextField(verbose_name='Текст')),
            ('published', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
            ('active', models.BooleanField(default=True, verbose_name='Опубликовано')),
            ('category', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='portal.category', verbose_name='Категория')),
        ], options={'verbose_name': 'Статья', 'verbose_name_plural': 'Статьи', 'ordering': ['-published', '-pk']}),
        migrations.CreateModel(name='Profile', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('session_key', models.CharField(max_length=40, unique=True, verbose_name='Ключ сессии')),
            ('created', models.DateTimeField(auto_now_add=True, verbose_name='Создан')),
            ('interests', models.ManyToManyField(blank=True, to='portal.category', verbose_name='Выбранные интересы')),
        ], options={'verbose_name': 'Профиль посетителя', 'verbose_name_plural': 'Профили посетителей'}),
        migrations.CreateModel(name='Interaction', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('kind', models.CharField(choices=[('view','Просмотр'),('like','Нравится'),('save','Избранное')], max_length=8, verbose_name='Действие')),
            ('created', models.DateTimeField(auto_now_add=True, verbose_name='Дата')),
            ('article', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='portal.article', verbose_name='Статья')),
            ('profile', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='portal.profile', verbose_name='Профиль')),
        ], options={'verbose_name': 'Действие посетителя', 'verbose_name_plural': 'Действия посетителей', 'ordering': ['-created'], 'constraints':[models.UniqueConstraint(fields=('profile','article','kind'), name='unique_interaction')]}),
    ]
