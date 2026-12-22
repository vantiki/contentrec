import unittest
from .engine import interest_scores, relevance

class EngineTests(unittest.TestCase):
    def test_weights(self):
        scores = interest_scores([1], [(2,'view'), (2,'like'), (2,'save')])
        self.assertEqual(scores[1], 5)
        self.assertEqual(scores[2], 8)
        self.assertGreater(relevance(2,scores), relevance(1,scores))
    def test_cold_start(self):
        scores = interest_scores([], [])
        self.assertEqual(relevance(1,scores), relevance(2,scores))
    def test_unread_priority(self):
        scores = interest_scores([1], [])
        self.assertGreater(relevance(1,scores), relevance(1,scores,True))
    def test_interest_removal(self):
        self.assertEqual(interest_scores([], [(1,'view')])[1],1)
