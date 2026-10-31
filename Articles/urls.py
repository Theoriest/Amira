from django.urls import path

from . import views

app_name = 'articles'

urlpatterns = [
    path('', views.article_list, name='article_list'),
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('studio/', views.studio, name='studio'),
    path('write/', views.write_article, name='write_article'),
    path('search/', views.article_search, name='article_search'),
    path('category/<slug:category_slug>/', views.article_by_category, name='category_articles'),
    path('add-category/', views.add_category, name='add_category'),
    path('<slug:slug>/', views.article_detail, name='article_detail'),
    path('<slug:slug>/edit/', views.edit_article, name='edit_article'),
    path('<slug:slug>/toggle-publish/', views.toggle_publish, name='toggle_publish'),
    path('<slug:slug>/comment/', views.article_detail, name='add_comment'),
]
