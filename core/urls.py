
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.login_view, name='login'),
    path('greeting/', views.greeting_view, name='greeting'),
    path('logout/', views.logout_view, name='logout'),
    path('books/', views.book_list_view, name='book_list'),
    path('books/compare/', views.compare_queries_view, name='compare_queries'),
    path('annotations/', views.annotations_view, name='annotations'),
    path('raw_sql/', views.raw_sql_view, name='raw_sql'),
]
