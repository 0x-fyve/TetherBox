from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('search_result', views.search_result, name='search_result'),
    path('detail/movie/<int:id>', views.detail, name='detail'),
    path('detail/tv/<int:id>', views.tv_detail, name='tv_detail'),
    path('detail/person/<int:id>', views.person, name='person')
]