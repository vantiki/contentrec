import json, re, html, logging, os
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urlparse, quote
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET

TOPICS = {'Технологии':'информационные технологии','Наука':'наука','Культура':'искусство культура','Спорт':'спорт','Путешествия':'путешествия','Образование':'образование'}

def fetch(url):
    with urlopen(Request(url, headers={'User-Agent':'ContentREC/3.0 local educational project'}), timeout=10) as r:
        return r.read(2_000_000)

def clean(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s or '')).split())

def wikipedia(topic):
    params={'action':'query','list':'search','srsearch':TOPICS.get(topic,topic),'srnamespace':0,'srlimit':5,'format':'json'}
    data=json.loads(fetch('https://ru.wikipedia.org/w/api.php?'+urlencode(params)))
    if 'error' in data: raise ValueError('API error')
    return [(x['title'],clean(x.get('snippet','')), 'Википедия', 'https://ru.wikipedia.org/?curid='+str(x['pageid'])) for x in data.get('query',{}).get('search',[])]

def news(topic):
    url='https://news.google.com/rss/search?'+urlencode({'q':TOPICS.get(topic,topic),'hl':'ru','gl':'RU','ceid':'RU:ru'})
    root=ET.fromstring(fetch(url)); result=[]
    for item in root.findall('./channel/item')[:25]:
        source=item.findtext('source') or 'Google Новости'
        title=item.findtext('title') or ''; link=item.findtext('link') or ''
        if title.endswith(' - '+source): title=title[:-len(source)-3]
        if title and urlparse(link).scheme=='https': result.append((title,'',source,link))
    return result

def bing(topic):
    root=ET.fromstring(fetch('https://www.bing.com/search?'+urlencode({'q':topic,'format':'rss'})))
    return [(x.findtext('title') or '',clean(x.findtext('description')),urlparse(x.findtext('link') or '').hostname or 'Bing',x.findtext('link') or '') for x in root.findall('./channel/item')[:25] if valid_url(x.findtext('link') or '')]

def bing_news(topic):
    root=ET.fromstring(fetch('https://www.bing.com/news/search?'+urlencode({'q':topic,'format':'rss'})))
    return [(x.findtext('title') or '',clean(x.findtext('description')),urlparse(x.findtext('link') or '').hostname or 'Bing Новости',x.findtext('link') or '') for x in root.findall('./channel/item')[:25] if valid_url(x.findtext('link') or '')]

def collect(topics, page=1):
    from .websearch import search
    from .topics import expanded
    jobs=[]
    for topic, adjacent in expanded(topics,page).items():
        query=TOPICS.get(topic,topic)
        q=query+('',' новости',' обсуждения',' обзоры')[(page-1)%4]
        jobs.extend((topic,name,fn) for name,fn in [
            ('DuckDuckGo',lambda t,q=q:search(q,page,'web')),
            ('Bing RSS',lambda t,q=q:bing(q)),
            ('Новости',lambda t,q=q:news(q)),('Википедия',wikipedia),('Mastodon',mastodon),
            ('Bluesky',lambda t,q=adjacent:bluesky(q)),('Hacker News',hackernews),
            ('Stack Exchange',stackexchange),('DEV Community',devto),('Хабр',habr),
            ('Смежная тема',lambda t,q=adjacent:news(q)),
            ('Публикации сообществ',lambda t,q=q:search(q,page,'social0'))])
    def run(job):
        topic,name,fn=job
        try:
            rows=fn(topic)
            if not rows: return topic,name,[], 'нет результатов'
            return topic,name,rows,False
        except Exception as exc:
            logging.getLogger(__name__).warning('%s: %s: %s',name,type(exc).__name__,exc)
            return topic,name,[],f'{type(exc).__name__}: {str(exc)[:180]}'
    with ThreadPoolExecutor(max_workers=6) as pool:
        results=list(pool.map(run,jobs))
        return results

# Public APIs and RSS, without accounts or scraping HTML pages.
EN = {'Технологии':'technology','Наука':'science','Культура':'art','Спорт':'sports','Путешествия':'travel','Образование':'education'}
STACK = {'Технологии':('stackoverflow','python'),'Наука':('physics','science'),'Культура':('music','music'),'Спорт':('sports','training'),'Путешествия':('travel','travel'),'Образование':('academia','learning')}

def valid_url(url):
    try:
        p = urlparse(url)
        return p.scheme in ('http','https') and bool(p.hostname) and not p.username and not p.password
    except ValueError: return False

def mastodon(topic):
    tag=EN.get(topic,topic).replace(' ','')
    tag=re.sub(r'[^\w]','',tag).replace('_','')
    if not tag: return []
    data=json.loads(fetch('https://mastodon.social/api/v1/timelines/tag/'+quote(tag,safe='')+'?limit=5'))
    out=[]
    for x in data:
        text=clean(x.get('content','')); url=x.get('url') or ''
        if text and valid_url(url): out.append((text[:150],text[:350],'Mastodon',url))
    return out

def hackernews(topic):
    data=json.loads(fetch('https://hn.algolia.com/api/v1/search?'+urlencode({'query':EN.get(topic,topic),'tags':'story','hitsPerPage':5})))
    return [(x['title'],'','Hacker News','https://news.ycombinator.com/item?id='+str(x['objectID'])) for x in data.get('hits',[]) if x.get('title') and str(x.get('objectID','')).isdigit()]

def stackexchange(topic):
    if topic not in STACK: return []
    site,query=STACK[topic]
    data=json.loads(fetch('https://api.stackexchange.com/2.3/search/advanced?'+urlencode({'site':site,'q':query,'sort':'relevance','order':'desc','pagesize':5})))
    return [(clean(x['title']),'','Stack Exchange',x['link']) for x in data.get('items',[]) if x.get('title') and valid_url(x.get('link',''))]

def devto(topic):
    if topic not in ('Технологии','Образование'): return []
    tag='programming' if topic=='Технологии' else 'learning'
    data=json.loads(fetch('https://dev.to/api/articles?'+urlencode({'tag':tag,'per_page':5})))
    return [(x['title'],clean(x.get('description','')),'DEV Community',x['url']) for x in data if x.get('title') and valid_url(x.get('url',''))]

def habr(topic):
    if topic not in ('Технологии','Наука','Образование'): return []
    hub={'Технологии':'programming','Наука':'popular_science','Образование':'study'}[topic]
    root=ET.fromstring(fetch('https://habr.com/ru/rss/hubs/'+hub+'/articles/?fl=ru'))
    return [(x.findtext('title') or '',clean(x.findtext('description')),'Хабр',x.findtext('link') or '') for x in root.findall('./channel/item')[:5] if x.findtext('title') and valid_url(x.findtext('link') or '')]


def bluesky(topic):
    data=json.loads(fetch('https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts?'+urlencode({'q':topic,'limit':15,'sort':'latest'})))
    out=[]
    for post in data.get('posts',[]):
        text=clean(post.get('record',{}).get('text',''))
        uri=post.get('uri',''); handle=post.get('author',{}).get('handle','')
        if text and handle and uri.startswith('at://'):
            out.append((text[:150],text[:350],'Bluesky','https://bsky.app/profile/'+quote(handle,safe='')+'/post/'+quote(uri.rsplit('/',1)[-1],safe='')))
    return out
