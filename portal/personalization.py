"""Django integration: build a profile model from data stored in SQLite."""
from django.core.cache import cache
from .models import Interaction
from .neural import Document, NeuralRecommender, fingerprint
from .topics import all_names


def article_document(article):
    return Document(article.category.name, article.title, article.summary)


def profile_model(profile, selected):
    if not selected:
        return None
    catalog = all_names()
    # In the unusual case that every catalog topic is selected, include
    # a neutral contrast topic. It is not shown as a recommendation.
    if not catalog - set(selected):
        catalog.add("Прочие материалы вне выбранного каталога")
    # Latest explicit ratings; persistent history stays in the database.
    ratings = list(Interaction.objects.filter(
        profile=profile, kind__in=[Interaction.Kind.LIKE, Interaction.Kind.DISLIKE]
    ).select_related("article__category").order_by("-created", "-pk")[:200])
    feedback = [(article_document(r.article), r.kind == Interaction.Kind.LIKE)
                for r in ratings]
    key = "neural-v1:" + str(profile.pk) + ":" + fingerprint(selected, catalog, feedback)
    model = cache.get(key)
    if model is None:
        model = NeuralRecommender().fit(selected, catalog, feedback)
        cache.set(key, model, 3600)
    return model


def rank_articles(articles, model, ratings):
    """Keep the original source quotas, but score and select using the MLP."""
    if not articles:
        return []
    probs = model.predict([article_document(a) for a in articles])
    buckets = {}
    for article, prob in zip(articles, probs):
        article.ml_probability = prob
        article.ml_score = round(100 * prob)
        article.rating = ratings.get(article.pk, "")
        buckets.setdefault(article.source, []).append(article)
    for bucket in buckets.values():
        bucket.sort(key=lambda a: (a.ml_probability, a.pk), reverse=True)
    chosen = []
    counts = {}
    while buckets and len(chosen) < 80:
        for source in sorted(buckets, key=lambda s: (
            s in ("Википедия", "Mastodon"), -buckets[s][0].ml_probability, s
        )):
            chosen.append(buckets[source].pop(0))
            counts[source] = counts.get(source, 0) + 1
            if not buckets[source] or (source in ("Википедия", "Mastodon") and counts[source] >= 5):
                del buckets[source]
            if len(chosen) >= 80:
                break
    return sorted(chosen, key=lambda a: (a.ml_probability, a.pk), reverse=True)
