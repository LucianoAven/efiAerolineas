from django.urls import path
from rest_framework.routers import DefaultRouter

from api.views import (
    AvionListCreateView,
    AvionRetrieveUpdateDestroyView,

    BoletoListCreateView,

    PasajeroViewSet,

    ReservaViewSet,

    UserListCreateView,
    UserRetrieveUpdateDestroyView,

    VueloViewSet,
)

# Crear router para ViewSets
router = DefaultRouter()
router.register(r'vuelos', VueloViewSet, basename='vuelo')
router.register(r'reservas', ReservaViewSet, basename='reserva')
router.register(r'pasajeros', PasajeroViewSet, basename='pasajero')

urlpatterns = [
    # User
    path(
        'users/', UserListCreateView.as_view(), name='user-list'
    ),
    path(
        'users/<int:pk>/', UserRetrieveUpdateDestroyView.as_view(), name='user-detail'
    ),

    # Avion
    path(
        'aviones/', AvionListCreateView.as_view(), name='avion-list'
    ),
    path(
        'aviones/<int:pk>/', AvionRetrieveUpdateDestroyView.as_view(), name='avion-detail'
    ),
    
    # Boleto
    path(
        'boletos/', BoletoListCreateView.as_view(), name='boleto-crear-desde-reserva'
    ),
]

# Combinar URLs manuales con las del router
urlpatterns += router.urls
