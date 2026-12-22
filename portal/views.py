from django.shortcuts import redirect, render, get_object_or_404
from django.db import transaction
from django.views.decorators.http import require_POST
from django.core.cache import cache
from .models import Article, Category, Profile, Interaction
from .personalization import profile_model, rank_articles
from .sources import collect, valid_url
from urllib.parse import urlencode, quote
from .topics import TREE, all_names, related
from .custom import TOPIC_ICONS, parse_queries, parse_links, history_queries


def profile_for(request):
    if not request.session.session_key: request.session.create()
    return Profile.objects.get_or_create(session_key=request.session.session_key)[0]


def home(request):
    profile=profile_for(request)
    selected=list(profile.interests.all())
    custom=list(request.session.get('custom_topics',[]))
    model = profile_model(profile, [c.name for c in selected])
    ratings = dict(profile.interaction_set.filter(kind__in=['like', 'dislike'])
                   .order_by('created', 'pk').values_list('article_id', 'kind'))
    groups=[]
    for cat in selected:
        candidates = list(Article.objects.filter(category=cat,active=True)
                          .exclude(source_url='').select_related('category')[:1000])
        articles = rank_articles(candidates, model, ratings)
        if cat.name in custom:
            for row in request.session.get('personal_links',[]):
                if row['topic']==cat.name:
                    articles.insert(0, {'title':row['title'],'source':row['source'],'source_url':row['url']})
        groups.append({'category':cat,'articles':articles, 'links':[], 'related': [x for x in related(cat.name) if x not in {c.name for c in selected}]})
    return render(request,'portal/home.html',{'tree':TREE.items(), 'icons':TOPIC_ICONS, 'selected_names':{c.name for c in selected}, 'categories':Category.objects.filter(name__in=TOPIC_ICONS),'custom_topics':custom,'selected':{c.pk for c in selected},'groups':groups,'ml_stats':model.stats if model else None,'notice':request.session.pop('notice','')})


def update(request, categories, force=False):
    from .collector import refresh_categories
    total, errors = refresh_categories(categories, force)
    request.session['notice']=f'Новых материалов: {total}.' + (' Источники без результатов или с ошибками: '+', '.join(errors)+'.' if errors else '')

@require_POST
def interests(request):
    profile=profile_for(request)
    categories=list(Category.objects.filter(pk__in=[int(x) for x in request.POST.getlist('categories') if x.isdigit()]))
    categories=[c for c in categories if c.name in TOPIC_ICONS]
    names=list(dict.fromkeys(request.POST.getlist('topics')))
    categories += [Category.objects.get_or_create(name=n, defaults={'icon':'•'})[0] for n in names if n in all_names() and n not in {c.name for c in categories}]
    categories += list(Category.objects.filter(name__in=request.session.get('custom_topics',[])).exclude(pk__in=[c.pk for c in categories]))
    profile.interests.set(categories)
    if request.POST.get("offline") == "1":
        request.session["notice"] = "Используются сохранённые материалы. Нейросеть работает локально."
    else:
        update(request,categories)
    return redirect('home')

@require_POST
def refresh(request):
    update(request,list(profile_for(request).interests.all()),True)
    return redirect('home')


@require_POST
def custom_search(request):
    profile=profile_for(request)
    queries=parse_queries(request.POST.get('queries',''))
    uploaded=request.FILES.get('history')
    if uploaded:
        if uploaded.size>2_000_000:
            request.session['notice']='Файл слишком большой (максимум 2 МБ).'; return redirect('home')
        queries += history_queries(uploaded.read().decode('utf-8-sig',errors='replace'))
    custom=list(dict.fromkeys(request.session.get('custom_topics',[])+queries))[:10]
    request.session['custom_topics']=custom
    cats=[]
    for q in custom:
        c,_=Category.objects.get_or_create(name=q,defaults={'icon':'🔎'})
        profile.interests.add(c); cats.append(c)
    update(request,cats)
    return redirect('home')

@require_POST
def remove_custom(request):
    name=request.POST.get('topic','')
    custom=request.session.get('custom_topics',[])
    if name in custom:
        request.session['custom_topics']=[x for x in custom if x!=name]
        request.session['personal_links']=[x for x in request.session.get('personal_links',[]) if x['topic']!=name]
        profile_for(request).interests.remove(*Category.objects.filter(name=name))
    return redirect('home')

@require_POST
def add_links(request):
    topic=request.POST.get('topic','').strip()[:80] or 'Мои материалы'
    rows=parse_links(request.POST.get('links',''))
    if not rows:
        request.session['notice']='Вставьте хотя бы одну корректную ссылку.'; return redirect('home')
    custom=request.session.get('custom_topics',[])
    if topic not in custom and len(custom)>=10:
        request.session['notice']='Максимум 10 собственных тем.'; return redirect('home')
    request.session['custom_topics']=list(dict.fromkeys(custom+[topic]))
    c,_=Category.objects.get_or_create(name=topic,defaults={'icon':'🔗'})
    profile_for(request).interests.add(c)
    old=request.session.get('personal_links',[])
    merged={(x['topic'],x['url']):x for x in old}
    for title,url,source in rows:
        merged[(topic,url)]={'topic':topic,'title':title,'url':url,'source':source+' · добавлено вручную'}
    request.session['personal_links']=list(merged.values())[:100]
    request.session['notice']='Ссылки сохранены локально.'
    return redirect('home')

@require_POST
def follow_topic(request):
    name=request.POST.get('topic','')
    if name in all_names():
        cat,_=Category.objects.get_or_create(name=name,defaults={'icon':'•'})
        profile_for(request).interests.add(cat)
        update(request,[cat])
    return redirect('home')


@require_POST
def rate_article(request, pk):
    profile = profile_for(request)
    article = get_object_or_404(Article, pk=pk, active=True,
                                category__in=profile.interests.all())
    kind = request.POST.get('kind')
    if kind not in ('like', 'dislike', 'clear'):
        from django.http import HttpResponseBadRequest
        return HttpResponseBadRequest("Unknown rating")
    with transaction.atomic():
        profile.interaction_set.filter(article=article, kind__in=['like', 'dislike']).delete()
        if kind != 'clear':
            Interaction.objects.create(profile=profile, article=article, kind=kind)
    request.session['notice'] = 'Оценка сохранена. Нейросеть обновила персональные рекомендации.'
    return redirect('home')
