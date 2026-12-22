from django.core.management.base import BaseCommand
from portal.neural import Document, NeuralRecommender
from portal.topics import all_names


class Command(BaseCommand):
    help = 'Автономная демонстрация обучения MLP на синтетических примерах (без сети и изменения БД).'

    def handle(self, *args, **options):
        catalog = all_names()
        docs = [
            Document('Игры', 'GTA V: новые машины', 'Гоночные автомобили и тюнинг'),
            Document('Игры', 'Minecraft строительство', 'Создание домов в Minecraft'),
            Document('Игры', 'GTA V: новый автомобиль', 'Гонки и тюнинг автомобилей'),
            Document('Игры', 'Minecraft: постройка дома', 'дом и строительство'),
        ]
        before = NeuralRecommender().fit(['Игры'], catalog)
        after = NeuralRecommender().fit(['Игры'], catalog, [(docs[0], 1), (docs[1], 0)])
        self.stdout.write('Синтетический пример: GTA (+), Minecraft (−). Последние две строки не обучающие.')
        self.stdout.write('Тема: Игры; оценки модели до → после обучения')
        for d, p, q in zip(docs, before.predict(docs), after.predict(docs)):
            self.stdout.write(f'{d.title}: {p*100:.1f}% → {q*100:.1f}%')
        self.stdout.write(f'Статистика обучения: {after.stats}')
