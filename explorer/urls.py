from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('project/new/', views.project_create, name='project_create'),
    path('project/<uuid:pk>/', views.project_detail, name='project_detail'),
    path('project/<uuid:pk>/solution/<uuid:solution_pk>/detail/', views.solution_detail, name='solution_detail'),
    path('project/<uuid:pk>/solution/<uuid:solution_pk>/ask/', views.solution_ask, name='solution_ask'),
]
