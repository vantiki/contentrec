from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'ContentREC — администрирование'
admin.site.site_title = 'ContentREC'
admin.site.index_title = 'Управление информационным ресурсом'
urlpatterns = [path('admin/', admin.site.urls), path('', include('portal.urls'))]
