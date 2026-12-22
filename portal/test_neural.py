import unittest
from .neural import Document, NeuralRecommender
from .topics import all_names


class NeuralTests(unittest.TestCase):
    def setUp(self):
        self.liked = Document('Игры', 'GTA V: новые машины', 'Гоночные автомобили и тюнинг')
        self.disliked = Document('Игры', 'Minecraft строительство', 'Создание домов в Minecraft')
        self.similar_good = Document('Игры', 'GTA V: новый автомобиль', 'Гонки и тюнинг автомобилей')
        self.similar_bad = Document('Игры', 'Minecraft: постройка дома', 'дом и строительство')

    def test_cold_start(self):
        model = NeuralRecommender().fit(['Игры'], all_names())
        good, bad = model.predict([self.liked, Document('Спорт', 'Футбол', 'Матч чемпионата')])
        self.assertGreater(good, bad)
        self.assertEqual(model.model.hidden_layer_sizes, (24, 12))
        self.assertGreater(model.stats['epochs'], 0)

    def test_feedback_and_generalization(self):
        model = NeuralRecommender().fit(['Игры'], all_names(),
                                       [(self.liked, 1), (self.disliked, 0)])
        good, bad, unseen_good, unseen_bad = model.predict([
            self.liked, self.disliked, self.similar_good, self.similar_bad])
        self.assertGreater(good, bad)
        self.assertGreater(unseen_good, unseen_bad)
        self.assertEqual(model.stats['ratings'], 2)

    def test_determinism(self):
        args = (['Игры'], all_names(), [(self.liked, 1)])
        self.assertEqual(NeuralRecommender().fit(*args).predict([self.liked]),
                         NeuralRecommender().fit(*args).predict([self.liked]))
