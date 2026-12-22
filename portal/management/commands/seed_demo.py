from django.core.management.base import BaseCommand
from portal.models import Article, Category
from urllib.parse import quote
from portal.custom import TOPIC_ICONS

DATA = {
 'Технологии': [('Python','Язык программирования и его особенности.'), ('Искусственный интеллект','История и направления искусственного интеллекта.'), ('Интернет вещей','Сети подключённых устройств.')],
 'Наука': [('Солнечная система','Планеты и другие объекты вокруг Солнца.'), ('Фотосинтез','Как растения преобразуют энергию света.'), ('Рэлеевское рассеяние','Физическое объяснение рассеяния света.')],
 'Культура': [('Импрессионизм','Художественное направление XIX века.'), ('Фотография','История и технологии фотографии.'), ('Джаз','Музыкальное направление и его развитие.')],
 'Спорт': [('Марафон','Бег на длинную дистанцию.'), ('Баскетбол','Командная игра с мячом.'), ('Велосипедный спорт','Дисциплины велосипедного спорта.')],
 'Путешествия': [('Амстердам','Город, его история и география.'), ('Байкал','Озеро и его природные особенности.'), ('Киото','История и культура японского города.')],
 'Образование': [('Интервальные повторения','Метод обучения с увеличивающимися интервалами.'), ('Мнемоника','Приёмы запоминания информации.'), ('Самообразование','Самостоятельное приобретение знаний.')],
}
class Command(BaseCommand):
    help = 'Добавляет каталог энциклопедических статей для автономной работы.'
    def handle(self, *args, **options):
        count = 0
        for name, icon in TOPIC_ICONS.items():
            Category.objects.update_or_create(name=name, defaults={"icon":icon})
        for name, items in DATA.items():
            cat, _ = Category.objects.get_or_create(name=name)
            for title, summary in items:
                url = 'https://ru.wikipedia.org/wiki/' + quote(title.replace(' ', '_'))
                _, created = Article.objects.get_or_create(category=cat, source_url=url, defaults={'title':title,'summary':summary,'body':'','source':'Википедия'})
                count += created
        self.stdout.write(self.style.SUCCESS(f'Добавлено: {count}'))
