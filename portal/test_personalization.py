from django.core.cache import cache
from django.test import TestCase, Client
from django.urls import reverse
from .models import Article, Category, Profile, Interaction
from .personalization import profile_model, rank_articles


class PersonalizationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.cat = Category.objects.create(name='Игры')
        self.good = Article.objects.create(category=self.cat, title='GTA V: новые машины',
            summary='Гоночные автомобили и тюнинг', source='Publisher A', source_url='https://example.com/a')
        self.bad = Article.objects.create(category=self.cat, title='Minecraft строительство',
            summary='Создание домов в Minecraft', source='Publisher B', source_url='https://example.org/b')
        self.client.get('/')
        self.profile = Profile.objects.get(session_key=self.client.session.session_key)
        self.profile.interests.add(self.cat)

    def test_feed_and_feedback_retraining(self):
        response = self.client.get('/')
        self.assertContains(response, 'нейросеть MLP')
        self.assertEqual(response.context['ml_stats']['ratings'], 0)
        self.assertEqual(self.client.post(reverse('rate_article', args=[self.good.pk]),
                                         {'kind': 'like'}).status_code, 302)
        self.client.post(reverse('rate_article', args=[self.bad.pk]), {'kind': 'dislike'})
        response = self.client.get('/')
        self.assertEqual(response.context['ml_stats']['ratings'], 2)
        articles = response.context['groups'][0]['articles']
        self.assertEqual(articles[0].pk, self.good.pk)
        self.assertGreater(articles[0].ml_score, articles[1].ml_score)
        self.assertContains(response, 'Сбросить')
        self.client.post(reverse('rate_article', args=[self.good.pk]), {'kind': 'dislike'})
        self.assertEqual(Interaction.objects.filter(profile=self.profile, article=self.good).count(), 1)
        self.client.post(reverse('rate_article', args=[self.good.pk]), {'kind': 'clear'})
        self.assertEqual(Interaction.objects.filter(profile=self.profile, article=self.good).count(), 0)
        self.assertEqual(self.client.get('/').context['ml_stats']['ratings'], 1)

    def test_profiles_are_isolated(self):
        self.client.post(reverse('rate_article', args=[self.good.pk]), {'kind': 'like'})
        other = Client()
        other.get('/')
        other_profile = Profile.objects.get(session_key=other.session.session_key)
        other_profile.interests.add(self.cat)
        self.assertEqual(other.get('/').context['ml_stats']['ratings'], 0)
        self.assertEqual(self.client.get('/').context['ml_stats']['ratings'], 1)

    def test_source_limits(self):
        candidates = [Article.objects.create(category=self.cat, title=f'GTA {i}', summary='GTA',
                      source='Википедия', source_url=f'https://example.com/wiki/{i}') for i in range(8)]
        candidates += [self.good, self.bad]
        model = profile_model(self.profile, ['Игры'])
        ranked = rank_articles(candidates, model, {})
        self.assertEqual(sum(a.source == 'Википедия' for a in ranked), 5)
        self.assertIn(self.good, ranked)
        self.assertIn(self.bad, ranked)

    def test_select_offline(self):
        from unittest.mock import patch
        with patch("portal.views.update") as collect:
            self.client.post(reverse("interests"), {"topics": ["Игры"], "offline": "1"})
            collect.assert_not_called()
        self.assertContains(self.client.get("/"), "GTA V: новые машины")
