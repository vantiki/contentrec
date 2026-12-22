"""Local content-based neural recommender. No network or database dependencies."""
from dataclasses import dataclass
import hashlib
import json
import warnings

import numpy as np
from scipy.sparse import hstack
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.neural_network import MLPClassifier

# Separate channels: category and actual article text. Character n-grams work
# with Russian word forms, English and user-defined topics.
CATEGORY = HashingVectorizer(analyzer="char", ngram_range=(2, 4),
                             n_features=256, alternate_sign=False)
CONTENT = HashingVectorizer(analyzer="char", ngram_range=(3, 5),
                            n_features=1024, alternate_sign=False)


@dataclass(frozen=True)
class Document:
    topic: str
    title: str = ""
    summary: str = ""


def features(documents):
    docs = list(documents)
    return hstack([
        2.0 * CATEGORY.transform([d.topic for d in docs]),
        CONTENT.transform([d.title + " " + d.summary for d in docs]),
    ], format="csr")


def fingerprint(selected, catalog, feedback):
    data = [sorted(set(selected)), sorted(set(catalog)),
            [(d.topic, d.title, d.summary, int(y)) for d, y in feedback]]
    return hashlib.sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest()


class NeuralRecommender:
    """Binary classification using weak topic labels and explicit article ratings."""

    def __init__(self):
        self.model = MLPClassifier(hidden_layer_sizes=(24, 12), activation="relu",
                                   solver="adam", learning_rate_init=0.005,
                                   max_iter=100, random_state=42, batch_size=32,
                                   tol=0.0005, n_iter_no_change=10)
        self.stats = {}

    def fit(self, selected, catalog, feedback=()):
        selected = sorted(set(selected))
        others = sorted(set(catalog) - set(selected))
        feedback = list(feedback)
        if not selected or not others:
            raise ValueError("Both selected and unselected topics are required.")
        # Chosen topics are positive weak labels; other topics are contrastive
        # examples, NOT a claim that the visitor dislikes those topics.
        # Balance both groups deterministically.
        n = max(len(selected), len(others))
        examples = [(Document(selected[i % len(selected)], selected[i % len(selected)] if i % 2 else ""), 1)
                    for i in range(n)]
        examples += [(Document(others[i % len(others)], others[i % len(others)] if i % 2 else ""), 0)
                     for i in range(n)]
        # Explicit ratings carry extra weight, without needing a global dataset.
        for doc, label in feedback:
            examples.extend([(doc, int(label))] * 16)
        x = features([d for d, _ in examples])
        y = np.asarray([label for _, label in examples])
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=ConvergenceWarning)
            self.model.fit(x, y)
        self.stats = {
            "selected": len(selected), "contrast": len(others),
            "ratings": len(feedback), "examples": len(examples),
            "epochs": int(self.model.n_iter_), "loss": round(float(self.model.loss_), 4),
            "accuracy": round(float(self.model.score(x, y)) * 100, 1),
        }
        return self

    def predict(self, documents):
        docs = list(documents)
        if not docs:
            return []
        idx = list(self.model.classes_).index(1)
        return self.model.predict_proba(features(docs))[:, idx].tolist()
