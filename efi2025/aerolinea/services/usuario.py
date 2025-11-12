
from typing import Optional
from django.contrib.auth.models import User
from aerolinea.repositories.usuario import UsuarioRepository


class UsuarioService:

    @staticmethod
    def crear_usuario(username: str, password: str, email: str, first_name: str = "", last_name: str = "") -> User:
        return UsuarioRepository.create(username, password, email, first_name, last_name)

    @staticmethod
    def eliminar_usuario(usuario_id: int) -> bool:
        usuario = UsuarioRepository.get_by_id(usuario_id)
        if not usuario:
            raise ValueError("Usuario no encontrado")
        return UsuarioRepository.delete(usuario)

    @staticmethod
    def actualizar_usuario(
        usuario_id: int,
        username: Optional[str] = None,
        password: Optional[str] = None,
        email: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> User:
        usuario = UsuarioRepository.get_by_id(usuario_id)
        if not usuario:
            raise ValueError("Usuario no encontrado")
        return UsuarioRepository.update(
            usuario=usuario,
            username=username,
            password=password,
            email=email,
            first_name=first_name,
            last_name=last_name
        )

    @staticmethod
    def obtener_usuario(usuario_id: int) -> Optional[User]:
        return UsuarioRepository.get_by_id(usuario_id)

    @staticmethod
    def listar_usuarios() -> list[User]:
        return UsuarioRepository.get_all()

    @staticmethod
    def obtener_por_username(username: str) -> Optional[User]:
        return UsuarioRepository.get_by_username(username)

    @staticmethod
    def obtener_por_email(email: str) -> Optional[User]:
        return UsuarioRepository.get_by_email(email)

    @staticmethod
    def obtener_por_staff_status(is_staff: bool) -> list[User]:
        return UsuarioRepository.get_by_staff_status(is_staff)
