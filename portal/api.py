import json, os, hmac
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Category, Article
from .collector import refresh_categories

@csrf_exempt
@require_http_methods(['POST'])
def search(request):
    # Local demo API; token required if configured, otherwise loopback only.
    token=os.environ.get('CONTENTREC_API_TOKEN','')
    if token:
        if not hmac.compare_digest(request.headers.get('Authorization',''), 'Bearer '+token): return JsonResponse({'error':'Unauthorized'},status=401)
    elif request.META.get('REMOTE_ADDR') not in ('127.0.0.1','::1') or request.headers.get('Origin') not in (None,'http://127.0.0.1:8000','http://localhost:8000'):
        return JsonResponse({'error':'Local API only'},status=403)
    if request.content_type!='application/json': return JsonResponse({'error':'Expected application/json'},status=415)
    try:
        data=json.loads(request.body)
        keywords=data['keywords']
        if isinstance(keywords,str): keywords=[keywords]
        if not isinstance(keywords,list) or not 1<=len(keywords)<=5 or any(not isinstance(k,str) or not k.strip() or len(k)>80 for k in keywords): raise ValueError()
        limit=max(1,min(100,int(data.get('limit',30))))
    except (ValueError,TypeError,KeyError): return JsonResponse({'error':'keywords: 1–5 strings, up to 80 chars'},status=400)
    cats=[Category.objects.get_or_create(name=k.strip(),defaults={'icon':'🔎'})[0] for k in dict.fromkeys(keywords)]
    count,errors=refresh_categories(cats,force=data.get('refresh',True) is True)
    return JsonResponse({'new':count,'errors':errors,'groups':[{'topic':c.name,'results':list(Article.objects.filter(category=c,active=True).values('title','summary','source','source_url')[:limit])} for c in cats]},json_dumps_params={'ensure_ascii':False})
