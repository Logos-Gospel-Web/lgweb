from django.urls import path

from . import views

urlpatterns = [
    path('purge', views.purge_cache_view, name='purge'),
    path('private/purge_cache', views.purge_cache_endpoint),
    path('private/purge_cache_if_needed', views.purge_cache_if_needed_endpoint),
]
