from django.urls import path
from . import views

app_name = 'articles'

urlpatterns = [
    # Article CRUD operations
    path('', views.article_list, name='article_list'),
    path('write/', views.write_article, name='write_article'),
    path('create/', views.create_article, name='create_article'),
    path('<slug:slug>/', views.article_detail, name='article_detail'),
    path('<int:article_id>/read/', views.read_article, name='read_article'),
    
    # Comments
    path('<int:article_id>/comment/', views.add_comment, name='add_comment'),
    
    # Search and Filter
    path('search/', views.article_search, name='article_search'),
    path('category/<slug:category_slug>/', views.article_by_category, name='category_articles'),
    
    # Category Management
    path('category/add/', views.add_category, name='add_category'),
]