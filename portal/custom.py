import json, csv, io
from urllib.parse import urlparse

TOPIC_ICONS = dict(zip(['Технологии','Наука','Культура','Спорт','Путешествия','Образование','Музыка','Кино и сериалы','Игры','Автомобили','Экономика','Бизнес','История','Кулинария','Здоровье','Природа','Космос','Мода','Психология','Дизайн','Книги','Новости','Фотография','Животные','Дом и сад','Кибербезопасность'], ['💻','🔬','🎭','⚽','✈️','📚','🎵','🎬','🎮','🚗','📈','💼','🏛️','🍳','🩺','🌿','🚀','👗','🧠','🎨','📖','📰','📷','🐾','🏡','🔐']))

def parse_queries(text):
    return list(dict.fromkeys(x.strip()[:80] for x in text.splitlines() if x.strip()))[:10]

def parse_links(text):
    rows=[]
    for line in text.splitlines()[:100]:
        parts=line.strip().split('\t',1)
        url=parts[-1].strip()
        try:
            p=urlparse(url)
            if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or len(url)>1000: continue
        except ValueError: continue
        rows.append((parts[0][:180] if len(parts)>1 else url[:180],url,p.hostname[:100]))
    return rows

def history_queries(text):
    from urllib.parse import parse_qs
    try: data=json.loads(text)
    except ValueError: data=None
    if isinstance(data,dict): data=data.get('Browser History',data.get('history',[]))
    if isinstance(data,list):
        urls=[x.get('url','') for x in data if isinstance(x,dict)]
    else: urls=[x.strip() for x in text.splitlines()]
    result=[]
    for url in urls:
        if not isinstance(url,str): continue
        try:
            p=urlparse(url)
            if p.hostname not in ('www.google.com','google.com','www.google.ru','google.ru','www.google.nl','google.nl','www.google.de','google.de','www.google.co.uk','google.co.uk') or p.path!='/search': continue
            q=parse_qs(p.query).get('q',[''])[0].strip()
            if q: result.append(q)
        except ValueError: continue
    return parse_queries('\n'.join(result))
