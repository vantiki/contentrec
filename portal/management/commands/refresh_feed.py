import time
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from portal.models import Category
from portal.collector import refresh_categories
class Command(BaseCommand):
    help='Refresh selected topics once, or periodically with --interval seconds.'
    def add_arguments(self,p):
        p.add_argument('--interval',type=int,default=0)
        p.add_argument('--keyword',action='append',default=[])
    def handle(self,*args,**opts):
        while True:
            close_old_connections()
            cats=list(Category.objects.filter(profile__isnull=False).distinct())
            for k in opts['keyword']:
                if k.strip():
                    c,_=Category.objects.get_or_create(name=k.strip()[:80],defaults={'icon':'🔎'})
                    if c not in cats: cats.append(c)
            n,errors=refresh_categories(cats,True)
            self.stdout.write(f'New: {n}; unavailable sources: {len(errors)}')
            if opts['interval']<=0: break
            time.sleep(max(60,opts['interval']))
