from django.db import models

class Category(models.Model):
    name = models.CharField('Название', max_length=80, unique=True)
    icon = models.CharField('Символ', max_length=12, default='▤')
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']
    def __str__(self):
        return self.name

class Article(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категория')
    title = models.CharField('Заголовок', max_length=180)
    summary = models.CharField('Описание', max_length=350)
    body = models.TextField('Текст')
    source = models.CharField('Источник', max_length=100, blank=True)
    source_url = models.URLField('Ссылка на оригинал', max_length=1000, blank=True)
    published = models.DateTimeField('Создано', auto_now_add=True)
    active = models.BooleanField('Опубликовано', default=True)
    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-published', '-pk']
    def __str__(self):
        return self.title

class Profile(models.Model):
    session_key = models.CharField('Ключ сессии', max_length=40, unique=True)
    interests = models.ManyToManyField(Category, blank=True, verbose_name='Выбранные интересы')
    created = models.DateTimeField('Создан', auto_now_add=True)
    class Meta:
        verbose_name = 'Профиль посетителя'
        verbose_name_plural = 'Профили посетителей'
    def __str__(self):
        return f'Посетитель {self.pk}'

class Interaction(models.Model):
    class Kind(models.TextChoices):
        VIEW = 'view', 'Просмотр'
        LIKE = 'like', 'Нравится'
        DISLIKE = 'dislike', 'Не интересно'
        SAVE = 'save', 'Избранное'
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, verbose_name='Профиль')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, verbose_name='Статья')
    kind = models.CharField('Действие', max_length=8, choices=Kind.choices)
    created = models.DateTimeField('Дата', auto_now_add=True)
    class Meta:
        verbose_name = 'Действие посетителя'
        verbose_name_plural = 'Действия посетителей'
        constraints = [models.UniqueConstraint(fields=['profile','article','kind'], name='unique_interaction')]
        ordering = ['-created']
    def __str__(self):
        return f'{self.profile}: {self.get_kind_display()} — {self.article}'

class SearchState(models.Model):
    category = models.OneToOneField(Category, on_delete=models.CASCADE)
    next_page = models.PositiveIntegerField(default=1)
