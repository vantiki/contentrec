import unittest
from .topics import TREE, all_names, related, expanded
class TopicTests(unittest.TestCase):
    def test_gta(self):
        self.assertIn('GTA',related('Игры'))
        self.assertIn('GTA V',related('GTA'))
        self.assertIn('GTA Online',related('GTA V'))
        self.assertNotIn('GTA V',related('GTA V'))
    def test_rotation(self):
        self.assertNotEqual(expanded(['GTA'],1),expanded(['GTA'],2))
    def test_unknown(self):
        self.assertEqual(expanded(['unknown'],1),{'unknown':'unknown'})
    def test_catalog(self):
        from .custom import TOPIC_ICONS
        self.assertEqual(set(TREE),set(TOPIC_ICONS))
        self.assertGreater(len(all_names()),150)
