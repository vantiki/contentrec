import json
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from django.core.management.base import BaseCommand, CommandError
from portal.models import Article, Category

class Command(BaseCommand):
    help = 'Загружает реальные статьи и вводные фрагменты из API Википедии.'
    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=5, help='Количество результатов на тему (1–20)')
    def handle(self, *args, **opts):
        limit = max(1,min(20,opts['limit']))
        topics = {'Технологии':'информационные технологии','Наука':'естественные науки','Культура':'история искусства','Спорт':'виды спорта','Путешествия':'достопримечательности мира','Образование':'методы обучения'}
        total = errors = 0
        for name, query in topics.items():
            params = {'action':'query','generator':'search','gsrsearch':query,'gsrnamespace':0,'gsrlimit':limit,'prop':'extracts|info','inprop':'url','exintro':1,'explaintext':1,'exlimit':'max','format':'json','formatversion':2}
            try:
                req = Request('https://ru.wikipedia.org/w/api.php?'+urlencode(params),headers={'User-Agent':'ContentRECLocal/2.0 (educational local article catalog)'})
                with urlopen(req, timeout=15) as response:
                    data=json.load(response)
                if 'error' in data: raise ValueError(str(data['error']))
                pages=data.get('query',{}).get('pages',[])
            except (OSError, ValueError) as exc:
                errors += 1
                self.stderr.write(f'{name}: {exc}')
                continue
            cat,_=Category.objects.get_or_create(name=name)
            for page in pages:
                body=page.get('extract','').strip(); url=page.get('fullurl',''); title=page.get('title','')
                if not body or not url.startswith('https://ru.wikipedia.org/') or not title: continue
                article,created=Article.objects.get_or_create(source_url=url,defaults={'category':cat,'title':title[:180],'source':'Википедия','summary':body[:300],'body':body})
                if not created and article.source=='Википедия':
                    article.body=body; article.summary=body[:300]; article.save(update_fields=['body','summary'])
                total+=1
            self.stdout.write(f'{name}: {len(pages)} результатов')
        self.stdout.write(f'Обработано материалов: {total}; ошибок источника: {errors}.')
        if errors == len(topics): raise CommandError('Источник недоступен. Локальный каталог сохранён.')
