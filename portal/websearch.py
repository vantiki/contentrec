"""Independent web search backends; do not silently substitute Wikipedia."""
from urllib.parse import urlparse
from .sources import valid_url

DOMAINS=['reddit.com','vk.com','t.me','youtube.com','facebook.com','bsky.app','dzen.ru','medium.com','habr.com']

def search(query, page=1, mode='web'):
    from ddgs import DDGS
    if mode.startswith('social'):
        query=f'{query} site:{DOMAINS[(page-1+int(mode.removeprefix("social") or 0))%len(DOMAINS)]}'
    elif mode=='recent':
        query += ' новости статьи'
    errors=[]
    for backend in ('duckduckgo','brave','bing'):
        try:
            rows=DDGS(timeout=8).text(query, region='wt-wt', safesearch='moderate', max_results=30, page=page if mode=='web' else 1, timelimit='m' if mode=='recent' else None, backend=backend)
            result=[]
            for r in rows:
                url=r.get('href') or r.get('url') or ''
                if not valid_url(url) or not r.get('title'): continue
                host=urlparse(url).hostname or ''
                if host=='wikipedia.org' or host.endswith('.wikipedia.org'): continue
                result.append((r['title'],r.get('body') or '',host,url))
            if result: return result
            errors.append(backend+': нет результатов')
        except Exception as exc:
            errors.append(f'{backend}: {type(exc).__name__}: {str(exc)[:100]}')
    raise RuntimeError('; '.join(errors))
