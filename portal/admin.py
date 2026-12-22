from django.contrib import admin
from .models import Article, Category, Interaction, Profile

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'source', 'active', 'published')
    list_filter = ('category', 'active')
    search_fields = ('title', 'summary')
    list_editable = ('active',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'created', 'event_count')
    filter_horizontal = ('interests',)
    readonly_fields = ('session_key', 'created')
    @admin.display(description='Число действий')
    def event_count(self, obj):
        return obj.interaction_set.count()
    def has_add_permission(self, request):
        return False

@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ('profile', 'article', 'kind', 'created')
    list_filter = ('kind', 'article__category')
    search_fields = ('article__title',)
    readonly_fields = ('created',)

from .models import SearchState
admin.site.register(SearchState)
admin.site.site_header = "ContentREC — администрирование"
