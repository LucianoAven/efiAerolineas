from rest_framework.permissions import IsAuthenticated, IsAdminUser

class AuthView:
    """
    Clase base para las vistas que requiere autenticacion
    """
    permission_classes = [IsAuthenticated]

class AuthAdminView:
    """
    Clase base para las vistas que requiere autenticacion de un usuario Admin
    """
    permission_classes = [IsAdminUser]

class DynamicPermissionViewSetMixin:
    """
    Mixin para ViewSets que necesitan permisos diferentes por acción:
    - Acciones de lectura: AuthView (IsAuthenticated)
    - Acciones de escritura: AuthAdminView (IsAdminUser)
    """
    
    # Definir qué acciones requieren permisos de admin
    admin_required_actions = ['create', 'update', 'partial_update', 'destroy']
    
    # Definir qué acciones solo requieren autenticación
    auth_required_actions = ['list', 'retrieve']
    
    def get_permissions(self):
        """
        Aplicar permisos diferentes según la acción usando los mixins existentes
        """
        # Obtener las listas de acciones (con valores por defecto si no están definidas)
        admin_actions = getattr(self, 'admin_required_actions', ['create', 'update', 'partial_update', 'destroy'])
        auth_actions = getattr(self, 'auth_required_actions', ['list', 'retrieve'])
        
        if self.action in admin_actions:
            # Para acciones de modificación: usar AuthAdminView
            permission_classes = [IsAdminUser]
        elif self.action in auth_actions:
            # Para acciones de lectura: usar AuthView  
            permission_classes = [IsAuthenticated]
        else:
            # Para acciones personalizadas: usar AuthView por defecto
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
