import unittest, sys
from types import SimpleNamespace
from unittest.mock import Mock, patch
from .websearch import search
class WebSearchTests(unittest.TestCase):
    def test_page_and_mapping(self):
        client=Mock(); client.text.return_value=[{'title':'Article','href':'https://example.org/a','body':'Text'}]
        with patch.dict(sys.modules,{'ddgs':SimpleNamespace(DDGS=Mock(return_value=client))}):
            self.assertEqual(search('Linux',3),[('Article','Text','example.org','https://example.org/a')])
            self.assertEqual(client.text.call_args.kwargs['page'],3)
    def test_social_rotation(self):
        client=Mock(); client.text.return_value=[{'title':'Post','href':'https://example.org/post'}]
        with patch.dict(sys.modules,{'ddgs':SimpleNamespace(DDGS=Mock(return_value=client))}):
            search('Linux',1,'social0'); a=client.text.call_args.args[0]
            search('Linux',2,'social0'); b=client.text.call_args.args[0]
            self.assertNotEqual(a,b); self.assertIn('site:',a)

    def test_fallback(self):
        client=Mock(); client.text.side_effect=[OSError('blocked'),[{'title':'Article','href':'https://example.org/a'}]]
        with patch.dict(sys.modules,{'ddgs':SimpleNamespace(DDGS=Mock(return_value=client))}):
            self.assertEqual(search('GTA')[0][2],'example.org')
            self.assertEqual([x.kwargs['backend'] for x in client.text.call_args_list],['duckduckgo','brave'])
