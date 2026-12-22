from django.core.cache import cache
from .models import Article
from .sources import collect, valid_url

def refresh_categories(categories, force=False):
    pending=[c for c in categories if force or not cache.get('loaded-'+str(c.pk))]
    total=0; errors=[]
    from .models import SearchState
    from collections import defaultdict
    batches=defaultdict(list)
    for c in pending:
        state,_=SearchState.objects.get_or_create(category=c)
        page=state.next_page
        state.next_page=page%8+1
        state.save(update_fields=['next_page'])
        batches[page].append(c)
    for page, cats in batches.items():
        by_name={c.name:c for c in cats}
        successful=set()
        for topic,source,rows,error in collect(by_name,page=page):
            if error: errors.append(f'{source} / {topic}: {error}'); continue
            if rows and source not in ('Википедия','Mastodon'): successful.add(topic)
            for title,summary,origin,url in rows:
                if not title or len(url)>1000 or not valid_url(url): continue
                _,created=Article.objects.get_or_create(category=by_name[topic],source_url=url,defaults={'title':title[:180],'summary':summary[:350],'body':'','source':origin[:100]})
                total+=int(created)
        for topic in successful: cache.set('loaded-'+str(by_name[topic].pk),True,900)
    return total,errors
