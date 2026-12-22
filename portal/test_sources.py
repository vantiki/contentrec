import unittest
from unittest.mock import patch
from .sources import wikipedia, news, collect
class SourceTests(unittest.TestCase):
    @patch('portal.sources.fetch',return_value=b'{"query":{"search":[{"title":"Python","pageid":12,"snippet":"<b>Python</b>"}]}}')
    def test_wiki(self,m):
        self.assertEqual(wikipedia('Технологии')[0],('Python','Python','Википедия','https://ru.wikipedia.org/?curid=12'))
    @patch('portal.sources.fetch',return_value=b'<rss><channel><item><title>Title - Site</title><link>https://example.com/a</link><source>Site</source></item></channel></rss>')
    def test_rss(self,m):
        self.assertEqual(news('Наука'),[('Title','','Site','https://example.com/a')])
    @patch('portal.sources.fetch',side_effect=OSError('offline'))
    @patch('portal.websearch.search',side_effect=OSError('offline'))
    def test_offline(self,m,fetch_mock):
        self.assertTrue(all(x[3] for x in collect(['Технологии'])))

class ExtraSourceTests(unittest.TestCase):
    @patch('portal.sources.fetch',return_value=b'[{"content":"<p>Science post</p>","url":"https://mastodon.social/@test/1"}]')
    def test_mastodon(self,m):
        from .sources import mastodon
        self.assertEqual(mastodon('Наука')[0][2],'Mastodon')
    @patch('portal.sources.fetch',return_value=b'{"hits":[{"title":"Science","objectID":"123"}]}')
    def test_hn(self,m):
        from .sources import hackernews
        self.assertEqual(hackernews('Наука')[0][3],'https://news.ycombinator.com/item?id=123')
    @patch('portal.sources.fetch',return_value=b'{"items":[{"title":"Question","link":"https://physics.stackexchange.com/questions/1"}]}')
    def test_stack(self,m):
        from .sources import stackexchange
        self.assertEqual(stackexchange('Наука')[0][2],'Stack Exchange')
    @patch('portal.sources.fetch',return_value=b'[{"title":"Article","url":"https://dev.to/test/article"}]')
    def test_dev(self,m):
        from .sources import devto
        self.assertEqual(devto('Технологии')[0][2],'DEV Community')
        self.assertEqual(devto('Спорт'),[])
    @patch('portal.sources.fetch',return_value=b'<rss><channel><item><title>Article</title><link>https://habr.com/ru/articles/1/</link></item></channel></rss>')
    def test_habr(self,m):
        from .sources import habr
        self.assertEqual(habr('Технологии')[0][2],'Хабр')

class WebAlwaysTests(unittest.TestCase):
    @patch('portal.sources.fetch',side_effect=OSError('offline'))
    @patch('portal.websearch.search',return_value=[('GTA article','','example.org','https://example.org/gta')])
    def test_web_always(self, search_mock, fetch_mock):
        rows=collect(['GTA V'],page=2)
        self.assertTrue(any(name=='DuckDuckGo' and data for _,name,data,_ in rows))
        self.assertTrue(any(c.args[1:]==(2,'web') for c in search_mock.call_args_list))
