from typing import Optional
from django.contrib.auth.models import User

class UsuarioRepository:
    """
    Clase que se conecta con la base de datos para manejar usuarios
    """
    @staticmethod
    def create(
        username: str,
        password: str,
        email: str,
        first_name: str = "",
        last_name: str = ""
    ) -> User:
        """
        Crear un nuevo usuario usando Django User.
        """
        return User.objects.create_user(
            username=username,
            password=password,
            email=email,
            first_name=first_name,
            last_name=last_name
        )
    
    @staticmethod
    def delete(usuario: User) -> bool:
        """
        Eliminar un usuario.
        """
        try:
            usuario.delete()
            return True
        except User.DoesNotExist:
            raise ValueError("No se encontró el usuario")

    @staticmethod
    def update(
        usuario: User,
        username: str = None,
        password: str = None,
        email: str = None,
        first_name: str = None,
        last_name: str = None
    ) -> User:
        """
        Actualizar un usuario (adaptado para Django User)
        """
        if username is not None:
            usuario.username = username
        if password is not None:
            usuario.set_password(password)  # Usar set_password para hash
        if email is not None:
            usuario.email = email
        if first_name is not None:
            usuario.first_name = first_name
        if last_name is not None:
            usuario.last_name = last_name
            
        usuario.save()
        return usuario

    @staticmethod
    def get_all() -> list[User]:
        """
        Obtener todos los usuarios.
        """
        return list(User.objects.all())
    
    @staticmethod
    def get_by_id(usuario_id: int) -> Optional[User]:
        """
        Obtener un usuario mediante su id.
        """
        try:
            return User.objects.get(id=usuario_id)
        except User.DoesNotExist:
            return None    

    @staticmethod
    def get_by_username(username: str) -> Optional[User]:
        """
        Obtener usuario por nombre de usuario.
        """
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            return None
    
    @staticmethod
    def get_by_email(email: str) -> Optional[User]:
        """
        Obtener usuario por email.
        """
        try:
            return User.objects.get(email=email)
        except User.DoesNotExist:
            return None
    
    @staticmethod
    def get_by_staff_status(is_staff: bool) -> list[User]:
        """
        Obtener usuarios por status de staff (adaptado para Django User).
        """
        return list(User.objects.filter(is_staff=is_staff))