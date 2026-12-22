from django.urls import path
from . import views
urlpatterns=[
    path("follow/", views.follow_topic, name="follow_topic"),path('',views.home,name='home'),path('interests/',views.interests,name='interests'),path('refresh/',views.refresh,name='refresh'),path('search/',views.custom_search,name='custom_search'),path('remove/',views.remove_custom,name='remove_custom'),path('links/',views.add_links,name='add_links')]
from .api import search as api_search
urlpatterns += [path('api/search/',api_search,name='api_search')]

urlpatterns += [path('rate/<int:pk>/', views.rate_article, name='rate_article')]
