from django.contrib.auth.models import User

from aerolinea.models import (
    Pasajero,
    Reserva, 
)

# Importar Services
from aerolinea.services.asiento import AsientoService
from aerolinea.services.avion import AvionService
from aerolinea.services.boleto import BoletoService
from aerolinea.services.pasajero import PasajeroService
from aerolinea.services.reserva import ReservaService
from aerolinea.services.vuelo import VueloService
# Nota: UsuarioService no se usa porque User es un modelo estándar de Django

from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend

from drf_spectacular.utils import (
    extend_schema_view,
    extend_schema,
    OpenApiResponse,
    OpenApiParameter    
)

from drf_spectacular.types import (
    OpenApiTypes, 
)

from api.permissions import TokenPermission
from api.mixins import AuthAdminView, AuthView, DynamicPermissionViewSetMixin
from api.serializers import (
    AvionSerializer,
    BoletoSerializer,
    UserSerializer,
    PasajeroSerializer,
    ReservaSerializer,
    VueloSerializer,
)


# Vistas para users
class UserListCreateView(AuthView, ListCreateAPIView):
    """
    GET /api/users/
        return -> [UserSerializer]

    POST /api/users/ -> Crear usuario
    
    Nota: Usa el modelo User estándar de Django en lugar de UsuarioService
    para mantener compatibilidad con el sistema de autenticación de Django
    Usa AuthView (IsAuthenticated) - los permisos están en el mixin
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer

    @extend_schema(
        summary="Listar usuarios",
        description="Devuelve una lista de usuarios paginada",
        tags=["Usuarios"],
        responses={
            200: OpenApiResponse(
                response=UserSerializer(many=True)
            )
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Crear Usuario",
        description="Crear un usuario",
        tags=["Usuarios"],
        request=UserSerializer,
        responses={
            201: OpenApiResponse(
                response=UserSerializer
            )
        }
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class UserRetrieveUpdateDestroyView(AuthAdminView, RetrieveUpdateDestroyAPIView):
    """
    GET /api/users/<pk>/
        return -> UserSerializer

    PUT /api/users/<pk>/ -> Actualiza totalmente
    PATCH /api/users/<pk>/ -> Actualiza parcialmente

    DELETE /api/users/<pk>/ -> Eliminar usuario
    
    Usa AuthAdminView (IsAdminUser) - solo administradores
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer

    @extend_schema(
        summary="Obtener un usuario específico",
        description="Devuelve un usuario específico",
        tags=["Usuarios"],
        responses={
            200: OpenApiResponse(
                response=UserSerializer
            ),
            404: OpenApiResponse(
                description="Usuario no encontrado"
            )
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(exclude=True)
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @extend_schema(exclude=True)
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(exclude=True)
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


# Vistas para aviones
class AvionListCreateView(AuthAdminView, ListCreateAPIView):
    """
    GET /api/aviones/
        return -> [AvionSerializer] - Lista todos los aviones usando AvionService

    POST /api/aviones/ -> Crear avion usando AvionService
    
    SOLO ADMINISTRADORES - Requiere is_staff=True (AuthAdminView)
    """
    serializer_class = AvionSerializer
    
    def get_queryset(self):
        """Usar AvionService para obtener la lista de aviones"""
        return AvionService.listar_aviones()
    
    @extend_schema(
        summary="Listar aviones registrados",
        description="Devuelve una lista de aviones paginada",
        tags=["Aviones"],
        responses={
            200: OpenApiResponse(
                response=AvionSerializer(many=True)
            )
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Crear Avión",
        description="Crea un nuevo avión en el sistema usando AvionService",
        tags=["Aviones"],
        request=AvionSerializer,
        responses={
            201: OpenApiResponse(
                response=AvionSerializer
            )
        }
    )
    def post(self, request, *args, **kwargs):
        """Crear avión usando AvionService"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                # Usar AvionService para crear el avión
                avion = AvionService.crear_avion(
                    modelo=serializer.validated_data['modelo'],
                    capacidad=serializer.validated_data['capacidad'],
                    filas=serializer.validated_data['filas'],
                    columnas=serializer.validated_data['columnas']
                )
                
                # Serializar y retornar el avión creado
                response_serializer = self.get_serializer(avion)
                return Response(response_serializer.data, status=status.HTTP_201_CREATED)
                
            except ValueError as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AvionRetrieveUpdateDestroyView(AuthAdminView, RetrieveUpdateDestroyAPIView):
    """
    GET /api/aviones/<pk>/
        return -> AvionSerializer + layout de asientos usando AvionService

    PUT /api/aviones/<pk>/ -> Actualiza totalmente usando AvionService
    PATCH /api/aviones/<pk>/ -> Actualiza parcialmente usando AvionService

    DELETE /api/aviones/<pk>/ -> Eliminar avion usando AvionService
    
    SOLO ADMINISTRADORES - Requiere is_staff=True (AuthAdminView)
    """
    serializer_class = AvionSerializer
    
    def get_object(self):
        """Usar AvionService para obtener el avión"""
        avion_id = self.kwargs.get('pk')
        avion = AvionService.obtener_avion(avion_id)
        if not avion:
            from django.http import Http404
            raise Http404("Avión no encontrado")
        return avion
    
    @extend_schema(
        summary="Obtener layout de asientos de un avión",
        description="Devuelve información del avión junto con el layout completo de todos sus asientos organizados por filas y columnas",
        tags=["Aviones"],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Información del avión y layout de asientos"
            ),
            404: OpenApiResponse(
                description="Avión no encontrado"
            )
        }
    )
    def get(self, request, *args, **kwargs):
        return self.retrieve(request, *args, **kwargs)

    @extend_schema(
        summary="Actualizar Avión",
        description="Actualiza un avión usando AvionService",
        tags=["Aviones"],
        request=AvionSerializer,
        responses={
            200: OpenApiResponse(response=AvionSerializer)
        }
    )
    def put(self, request, *args, **kwargs):
        """Actualizar avión usando AvionService"""
        avion_id = self.kwargs.get('pk')
        
        # Verificar que el avión existe
        if not AvionService.obtener_avion(avion_id):
            return Response(
                {'error': 'Avión no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                # Usar AvionService para actualizar
                avion_actualizado = AvionService.actualizar_avion(
                    avion_id=avion_id,
                    modelo=serializer.validated_data.get('modelo'),
                    capacidad=serializer.validated_data.get('capacidad'),
                    filas=serializer.validated_data.get('filas'),
                    columnas=serializer.validated_data.get('columnas')
                )
                
                response_serializer = self.get_serializer(avion_actualizado)
                return Response(response_serializer.data)
                
            except ValueError as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(exclude=True)
    def patch(self, request, *args, **kwargs):
        return Response(
            {'error': 'PATCH no soportado. Use PUT para actualización completa'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    @extend_schema(
        summary="Eliminar Avión",
        description="Elimina un avión usando AvionService",
        tags=["Aviones"],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Avión eliminado exitosamente"
            )
        }
    )
    def delete(self, request, *args, **kwargs):
        """Eliminar avión usando AvionService"""
        avion_id = self.kwargs.get('pk')
        
        try:
            # Usar AvionService para eliminar
            eliminado = AvionService.eliminar_avion(avion_id)
            if eliminado:
                return Response(
                    {'mensaje': f'Avión con ID {avion_id} eliminado exitosamente'},
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {'error': 'No se pudo eliminar el avión'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def retrieve(self, request, *args, **kwargs):
        # Usar AvionService en lugar de get_object()
        avion_id = self.kwargs.get('pk')
        avion = AvionService.obtener_avion(avion_id)
        
        if not avion:
            return Response(
                {'error': 'Avión no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(avion)
        
        # Usar AsientoService para obtener los asientos
        asientos = AsientoService.obtener_asientos_por_avion(avion.id)
        asientos_data = []
        for asiento in asientos:
            asientos_data.append({
                'id': asiento.id,
                'numero': asiento.numero,
                'fila': asiento.fila,
                'columna': asiento.columna,
                'tipo': asiento.tipo,
                'estado': asiento.estado
            })
        
        data = serializer.data
        data['asientos'] = asientos_data
        
        return Response(data)
    

@extend_schema_view(
    retrieve=extend_schema(
        summary="Consultar información de un pasajero",
        description="Devuelve únicamente la información básica del pasajero (sin sus reservas)",
        tags=["Pasajeros"],
        responses={
            200: OpenApiResponse(
                response=PasajeroSerializer,
                description="Información básica del pasajero"
            ),
            404: OpenApiResponse(
                description="Pasajero no encontrado"
            )
        }
    ),

    list=extend_schema(
        summary="Listar pasajeros",
        description="Devuelve una lista de todos los pasajeros registrados",
        tags=["Pasajeros"],
        responses={
            200: OpenApiResponse(
                response=PasajeroSerializer(many=True)
            )
        }
    ),

    create=extend_schema(
        summary="Crear un nuevo pasajero",
        description="Crea un nuevo pasajero en el sistema",
        tags=["Pasajeros"],
        request=PasajeroSerializer,
        responses={201: PasajeroSerializer},
    ),

    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
)


class PasajeroViewSet(viewsets.ModelViewSet):
    """
    GET /api/pasajeros/<pk>/
        return -> PasajeroSerializer - Solo datos del pasajero

    GET /api/pasajeros/<pk>/reservas/
        return -> Todas las reservas del pasajero
    """
    permission_classes = [TokenPermission] 

    queryset = Pasajero.objects.all()
    serializer_class = PasajeroSerializer

    @extend_schema(
        summary="Obtener todas las reservas de un pasajero",
        description="Devuelve información completa del pasajero junto con todas sus reservas asociadas (pendientes, confirmadas y canceladas)",
        tags=["Pasajeros"],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Información del pasajero y todas sus reservas"
            ),
            404: OpenApiResponse(
                description="Pasajero no encontrado"
            )
        }
    )
    @action(detail=True, methods=['get'], url_path='reservas')
    def obtener_reservas(self, request, pk=None):
        """        
        Obtener pasajero con todas sus reservas usando Service-Repository
        
        GET /api/pasajeros/{id}/reservas/
        """
        # Usar Service en lugar de acceso directo al modelo
        pasajero = PasajeroService.obtener_pasajero(pk)
        if not pasajero:
            return Response(
                {'error': 'Pasajero no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Obtener todas las reservas del pasajero usando Service
        reservas = ReservaService.obtener_por_pasajero(pk)
        
        # Serializar el pasajero
        pasajero_serializer = self.get_serializer(pasajero)
        
        # Serializar las reservas
        reservas_serializer = ReservaSerializer(reservas, many=True)
        
        # Construir respuesta con pasajero y todas sus reservas
        data = {
            'pasajero': pasajero_serializer.data,
            'total_reservas': len(reservas),
            'reservas': reservas_serializer.data
        }
        
        return Response(data)


@extend_schema_view(
    list=extend_schema(
        summary="Listar y filtrar vuelos disponibles",
        description="Devuelve una lista de vuelos disponibles con distintos filtros",
        tags=["Vuelos"],
        parameters=[
            OpenApiParameter(
                name='origen',
                description='Filtrar por ciudad de origen exacta',
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name='destino',
                description='Filtrar por ciudad de destino exacta',
                required=False,
                type=OpenApiTypes.STR,
            ),
            OpenApiParameter(
                name='fecha_salida',
                description='Filtrar por fecha de salida (YYYY-MM-DD)',
                required=False,
                type=OpenApiTypes.DATE,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=VueloSerializer(many=True)
            )
        }
    ),

    retrieve=extend_schema(
        summary="Obtener detalles de un vuelo",
        description="Devuelve los detalles de un vuelo específico",
        tags=["Vuelos"],
        responses={
            200: OpenApiResponse(
                response=VueloSerializer()
            )
        }
    ),

    create=extend_schema(
        summary="Crea un nuevo Vuelo",
        description="Crea un nuevo vuelo",
        tags=["Vuelos"],
        request=VueloSerializer,
        responses={
            201: OpenApiResponse(
                response=VueloSerializer
            )
        }
    ),

    update=extend_schema(
        summary="Actualiza Vuelo",
        description="Actualiza un vuelo",
        tags=["Vuelos"],
        request=VueloSerializer,
        responses={
            200: OpenApiResponse(
                response=VueloSerializer
            )
        }
    ),

    partial_update=extend_schema(exclude=True),

    destroy=extend_schema(
        summary="Elimina Vuelo",
        description="Elimina un vuelo",
        tags=["Vuelos"],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT
            )
        }
    ),
)

# Vista para vuelos
class VueloViewSet(DynamicPermissionViewSetMixin, viewsets.ModelViewSet):
    """
    GENERA COMPLETAMENTE EL CRUD usando VueloService donde sea apropiado
    Y GENERA LAS RUTAS usando mixins para permisos dinámicos:
        - GET /api/vuelos/ - Lista usando VueloService.listar_vuelos() [IsAuthenticated]
        - POST /api/vuelos/ - Crea usando VueloService.crear_vuelo() [IsAdminUser]
        - GET /api/vuelos/{pk} - Obtiene usando VueloService.obtener_vuelo() [IsAuthenticated]
        - PUT /api/vuelos/{pk} - [IsAdminUser]
        - DELETE /api/vuelos/{pk} - [IsAdminUser]
    
    Acciones personalizadas:
        - GET /api/vuelos/{pk}/asiento_numero={numero}/ - Verificar asiento [IsAuthenticated]
        - GET /api/vuelos/{pk}/pasajeros/ - Listar pasajeros [IsAdminUser] 🔒
    
    FILTROS DISPONIBLES:
        - ?origen=Buenos Aires
        - ?destino=Madrid
        - ?fecha_salida=2025-11-05
        - Combinados: ?origen=Buenos Aires&destino=Madrid
    """


    serializer_class = VueloSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {
        'origen': ['exact'],
        'destino': ['exact'], 
        'fecha_salida': ['date'],
    }
    
    # Definir acciones personalizadas que solo requieren autenticación (no admin)
    auth_required_actions = ['list', 'retrieve', 'verificar_disponibilidad_asiento']
    
    # Definir acciones que requieren permisos de administrador
    admin_required_actions = ['create', 'update', 'partial_update', 'destroy', 'listar_pasajeros']
    
    def get_queryset(self):
        """Usar VueloService para obtener la lista de vuelos"""
        return VueloService.listar_vuelos()

    @extend_schema(
        summary="Verificar disponibilidad de un asiento en un vuelo",
        description="Verifica si un asiento específico está disponible en un vuelo determinado",
        tags=["Vuelos"],
        parameters=[
            OpenApiParameter(
                name='asiento_numero',
                description='Número del asiento a verificar (ej: 1A, 15B)',
                required=True,
                type=OpenApiTypes.STR,
                location=OpenApiParameter.PATH
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Información de disponibilidad del asiento"
            ),
            404: OpenApiResponse(
                description="Asiento no encontrado"
            )
        }
    )

    @action(detail=True, methods=['get'], url_path='asiento_numero=(?P<asiento_numero>[^/.]+)')
    def verificar_disponibilidad_asiento(self, request, pk=None, asiento_numero=None):
        """
        Verificar disponibilidad de un asiento en este vuelo por número
        
        GET /api/vuelos/{id}/asiento_numero={asiento_numero}/
        """
        try:
            vuelo = self.get_object()  # Obtiene el vuelo automáticamente
            
            # Convertir asiento_numero a entero si es necesario
            try:
                numero_int = int(asiento_numero)
            except ValueError:
                return Response({
                    'error': f'El número de asiento "{asiento_numero}" debe ser un número entero',
                    'disponible': False
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Buscar el asiento por número usando Service
            asientos_avion = AsientoService.obtener_asientos_por_avion(vuelo.avion_id.id)
            asiento = next((a for a in asientos_avion if a.numero == numero_int), None)
            
            if not asiento:
                return Response({
                    'error': f'Asiento número {numero_int} no encontrado en este vuelo',
                    'disponible': False
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Verificar disponibilidad
            disponible = asiento.estado == 'disponible'
            
            return Response({
                'disponible': disponible,
                'asiento': {
                    'id': asiento.id,
                    'numero': asiento.numero,
                    'fila': asiento.fila,
                    'columna': asiento.columna,
                    'tipo': asiento.tipo,
                    'estado': asiento.estado
                },
                'vuelo': {
                    'id': vuelo.id,
                    'origen': vuelo.origen,
                    'destino': vuelo.destino,
                    'avion': vuelo.avion_id.modelo
                },
                'mensaje': f'Asiento {asiento.numero} ({asiento.fila}{asiento.columna}) {"disponible" if disponible else "no disponible"}'
            })
            
        except Exception as e:
            return Response({
                'error': f'Error al verificar disponibilidad: {str(e)}',
                'disponible': False
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



    @extend_schema(
        summary="Reporte para obtener listado de pasajeros por vuelo",
        description="Genera un reporte completo con la lista de todos los pasajeros registrados en un vuelo específico",
        tags=["Vuelos"],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Lista de pasajeros del vuelo"
            ),
            404: OpenApiResponse(
                description="Vuelo no encontrado"
            )
        }
    )
    @action(detail=True, methods=['get'], url_path='pasajeros')
    def listar_pasajeros(self, request, pk=None):
        """
        Obtener listado de todos los pasajeros de un vuelo
        
        GET /api/vuelos/{id}/pasajeros/
        """
        try:
            vuelo = self.get_object()
            
            # Obtener reservas del vuelo usando Service
            todas_reservas = ReservaService.listar_reservas()
            reservas = [r for r in todas_reservas if r.vuelo_id.id == vuelo.id]
            pasajeros = [reserva.pasajero_id for reserva in reservas]
            
            # Serializar los pasajeros
            pasajeros_data = []
            for pasajero in pasajeros:
                pasajeros_data.append({
                    'id': pasajero.id,
                    'nombre': pasajero.nombre,
                    'documento': pasajero.documento,
                    'email': pasajero.email,
                    'telefono': pasajero.telefono
                })
            
            return Response({
                'vuelo': {
                    'id': vuelo.id,
                    'origen': vuelo.origen,
                    'destino': vuelo.destino,
                    'fecha_salida': vuelo.fecha_salida
                },
                'total_pasajeros': len(pasajeros_data),
                'pasajeros': pasajeros_data
            })
            
        except Exception as e:
            return Response(
                {'error': f'Error al obtener pasajeros del vuelo: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def destroy(self, request, *args, **kwargs):
        """
        Eliminar vuelo usando VueloService
        
        DELETE /api/vuelos/{pk}/
        """
        vuelo_id = self.kwargs.get('pk')
        
        try:
            # Usar VueloService para eliminar
            eliminado = VueloService.eliminar_vuelo(vuelo_id)
            if eliminado:
                return Response(
                    {'mensaje': f'Vuelo con ID {vuelo_id} eliminado exitosamente'},
                    status=status.HTTP_200_OK
                )
            else:
                return Response(
                    {'error': 'No se pudo eliminar el vuelo'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


@extend_schema_view(
    list=extend_schema(
        summary="Listar todas las reservas",
        description="Devuelve una lista de todas las reservas en el sistema",
        tags=["Reservas"],
        responses={
            200: OpenApiResponse(
                response=ReservaSerializer(many=True)
            )
        }
    ),

    retrieve=extend_schema(
        summary="Obtener detalles de una reserva",
        description="Devuelve los detalles de una reserva específica",
        tags=["Reservas"],
        responses={
            200: OpenApiResponse(
                response=ReservaSerializer
            ),
            404: OpenApiResponse(
                description="Reserva no encontrada"
            )
        }
    ),

    create=extend_schema(
        summary="Seleccionar un asiento disponible y crear una reserva para un pasajero en un vuelo",
        description="Permite crear una nueva reserva en el sistema",
        tags=["Reservas"],
        request=ReservaSerializer,
        responses={
            201: OpenApiResponse(
                response=ReservaSerializer
            )
        }
    ),

    update=extend_schema(
        summary="Cambiar estado de una reserva",
        description="Permite cambiar el estado de una reserva existente",
        tags=["Reservas"],
        request=ReservaSerializer,
        responses={
            200: OpenApiResponse(
                response=ReservaSerializer
            )
        }
    ),

    partial_update=extend_schema(exclude=True),

    destroy=extend_schema(exclude=True)
)

# Vista para reservas
class ReservaViewSet(DynamicPermissionViewSetMixin, viewsets.ModelViewSet):
    """
    ViewSet completo para Reservas - CRUD automático
    
    GET /api/reservas/ - Listar todas las reservas
    POST /api/reservas/ - Crear nueva reserva
    GET /api/reservas/{id}/ - Obtener una reserva
    PUT/PATCH /api/reservas/{id}/ - Actualizar reserva
    DELETE /api/reservas/{id}/ - Eliminar reserva
    PATCH /api/reservas/{id}/cambiar_estado/ - Cambiar estado
    """


    auth_required_actions = ['retrieve', 'reservas_por_pasajero']

    admin_required_actions = ['list', 'create', 'update', 'partial_update', 'destroy']

    queryset = Reserva.objects.all().order_by('-fecha_reserva')
    serializer_class = ReservaSerializer

    @extend_schema(
        summary="Reportes para obtener las reservas activas de un pasajero",
        description="Genera un reporte detallado con todas las reservas activas asociadas a un pasajero específico",
        tags=["Reservas"],
        parameters=[
            OpenApiParameter(
                name='pasajero_id',
                description='ID del pasajero para obtener sus reservas',
                required=True,
                type=OpenApiTypes.INT,
                location=OpenApiParameter.PATH
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Información del pasajero y sus reservas"
            ),
            404: OpenApiResponse(
                description="Pasajero no encontrado"
            ),
            400: OpenApiResponse(
                description="ID de pasajero inválido"
            )
        }
    )
    @action(detail=False, methods=['get'], url_path='pasajero/(?P<pasajero_id>[^/.]+)')
    def reservas_por_pasajero(self, request, pasajero_id=None):
        """
        Listar todas las reservas activas de un pasajero usando Services
        
        GET /api/reservas/pasajero/{pasajero_id}/
        """
        try:
            
            pasajero = PasajeroService.obtener_pasajero(int(pasajero_id))
            if not pasajero:
                return Response(
                    {'error': 'Pasajero no encontrado'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Obtener reservas usando Service
            todas_reservas = ReservaService.obtener_por_pasajero(int(pasajero_id))
            
            # Filtrar solo reservas activas (pendientes o confirmadas)
            reservas = [reserva for reserva in todas_reservas if reserva.estado in ['pendiente', 'confirmada']]
            
            # Serializar las reservas
            serializer = self.get_serializer(reservas, many=True)
            
            return Response({
                'pasajero': {
                    'id': pasajero.id,
                    'nombre': pasajero.nombre,
                    'documento': pasajero.documento,
                    'email': pasajero.email
                },
                'total_reservas': len(reservas),
                'reservas': serializer.data
            })
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def create(self, request, *args, **kwargs):
        """
        Crear nueva reserva usando Service-Repository
        
        POST /api/reservas/
        Campos requeridos: vuelo_id, pasajero_id, asiento_id
        """
        # Validar campos requeridos
        vuelo_id = request.data.get('vuelo_id')
        pasajero_id = request.data.get('pasajero_id')
        asiento_id = request.data.get('asiento_id')
        
        if not all([vuelo_id, pasajero_id, asiento_id]):
            return Response(
                {
                    'error': 'Los campos vuelo_id, pasajero_id y asiento_id son requeridos',
                    'campos_requeridos': ['vuelo_id', 'pasajero_id', 'asiento_id']
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Obtener objetos usando Services
            vuelo = VueloService.obtener_vuelo(vuelo_id)
            pasajero = PasajeroService.obtener_pasajero(pasajero_id)
            
            # Obtener asiento usando AsientoService
            asiento = AsientoService.obtener_asiento(asiento_id)
            
            # Verificar que todos los objetos existan
            if not vuelo:
                return Response(
                    {'error': f'Vuelo con ID {vuelo_id} no encontrado'},
                    status=status.HTTP_404_NOT_FOUND
                )
            if not pasajero:
                return Response(
                    {'error': f'Pasajero con ID {pasajero_id} no encontrado'},
                    status=status.HTTP_404_NOT_FOUND
                )
            if not asiento:
                return Response(
                    {'error': f'Asiento con ID {asiento_id} no encontrado'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Validaciones básicas
            if asiento.avion_id != vuelo.avion_id:
                return Response(
                    {'error': 'El asiento no pertenece al avión del vuelo seleccionado'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Obtener estado del request (por defecto 'pendiente')
            estado = request.data.get('estado', 'pendiente')
            
            # Crear reserva usando Service con estado personalizado
            reserva = ReservaService.crear_reserva_completa(vuelo, pasajero, asiento, estado)
            
            # Serializar y retornar la reserva creada
            serializer = self.get_serializer(reserva)
            return Response(
                {
                    'mensaje': 'Reserva creada exitosamente',
                    'reserva': serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': f'Error interno: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class BoletoListCreateView(AuthAdminView, ListCreateAPIView):
    """
    GET /api/boletos/ - Listar todos los boletos con filtros avanzados
    
    FILTROS DISPONIBLES:
    - ?codigo_barra=F9E84303 (buscar código exacto)

    """

    serializer_class = BoletoSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {
        'codigo_barra': ['exact'],
    }
    
    def get_queryset(self):
        """Usar BoletoService para obtener la lista de boletos"""
        return BoletoService.listar_boletos()

    @extend_schema(
        summary="Listar y filtrar boletos por código de barra",
        description="Devuelve una lista de boletos con múltiples opciones de filtrado disponibles",
        tags=["Boletos"],
        parameters=[
            OpenApiParameter(
                name='codigo_barra',
                description='Buscar por código de barra exacto (ej: F9E84303)',
                required=False,
                type=OpenApiTypes.STR,
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=BoletoSerializer(many=True),
                description="Lista de boletos filtrados"
            )
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Crear boleto desde reserva confirmada",
        description="Genera un boleto a partir de una reserva confirmada usando el servicio especializado",
        tags=["Boletos"],
        request={
            "type": "object", 
            "properties": {
                "reserva_id": {
                    "type": "integer",
                    "description": "ID de la reserva confirmada"
                }
            },
            "required": ["reserva_id"]
        },
        responses={
            201: OpenApiResponse(
                response=BoletoSerializer,
                description="Boleto creado exitosamente"
            ),
            400: OpenApiResponse(
                description="Datos inválidos o reserva no confirmada"
            ),
            404: OpenApiResponse(
                description="Reserva no encontrada"
            )
        }
    )

    def post(self, request, *args, **kwargs):
        """Crear boleto desde reserva confirmada usando Service"""
        reserva_id = request.data.get('reserva_id')
        
        if not reserva_id:
            return Response(
                {'error': 'El campo reserva_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Usar el Service para crear el boleto
            boleto = BoletoService.crear_boleto_desde_reserva(reserva_id)
            
            serializer = self.get_serializer(boleto)
            return Response({
                'mensaje': 'Boleto creado exitosamente',
                'boleto': serializer.data
            }, status=status.HTTP_201_CREATED)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
