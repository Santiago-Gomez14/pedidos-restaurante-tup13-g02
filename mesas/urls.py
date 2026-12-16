from django.urls import path

from mesas import views

app_name = 'mesas'

urlpatterns = [
    path('', views.lista, name='lista'),
    path('nueva/', views.crear, name='crear'),
    path('<int:pk>/', views.detalle, name='detalle'),
    path('<int:pk>/editar/', views.editar, name='editar'),
    path('<int:pk>/eliminar/', views.eliminar, name='eliminar'),
    path('salon/', views.plano, name='plano'),
    path('salon/<int:pk>/ubicar/', views.ubicar, name='ubicar'),
    path('salon/<int:pk>/liberar/', views.liberar, name='liberar'),
    path('salon/armar/', views.armar, name='armar'),
    path('salon/armar/mesa/<int:pk>/', views.armar_mesa, name='armar_mesa'),
    path('salon/armar/elemento/<int:pk>/', views.armar_elemento, name='armar_elemento'),
    path('salon/armar/elemento/nuevo/', views.nuevo_elemento, name='nuevo_elemento'),
]
