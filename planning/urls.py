from django.urls import path
from . import views

app_name = 'planning'

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('materiais/', views.lista_materiais, name='lista_materiais'),
    path('requisicoes/', views.lista_requisicoes, name='lista_requisicoes'),
]
