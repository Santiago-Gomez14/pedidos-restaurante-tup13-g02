from django.urls import path
from . import views

app_name = 'platos'

urlpatterns = [
    path('', views.lista_platos, name='lista'),
    path('nuevo/', views.crear_plato, name='crear'),
    path('editar/<int:plato_id>/', views.editar_plato, name='editar'),
    path('cambiar-estado/<int:plato_id>/', views.toggle_activo_plato, name='toggle_activo'),
]