"""Pure Python demonstration of a rule-based recommendation algorithm."""
from collections import Counter

WEIGHTS = {'view': 1, 'like': 3, 'save': 4}
SELECTED_WEIGHT = 5

def interest_scores(selected_categories, events):
    """events: iterable of (category_id, interaction_kind); unique per article/kind."""
    scores = Counter({category: SELECTED_WEIGHT for category in selected_categories})
    for category, kind in events:
        scores[category] += WEIGHTS.get(kind, 0)
    return scores

def relevance(category_id, scores, viewed=False):
    # Prefer new articles within the same category; do not hide previously read ones.
    return 2 * scores.get(category_id, 0) + (0 if viewed else 1)
