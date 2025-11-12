
from typing import Optional, List
from datetime import datetime
import uuid
from aerolinea.models import Reserva, Vuelo, Pasajero, Asiento
from aerolinea.repositories.reserva import ReservaRepository
from aerolinea.repositories.pasajero import PasajeroRepository


class ReservaService:
    """
    Service para manejar la lógica de negocio de Reservas
    """

    @staticmethod
    def crear_reserva_completa(vuelo: Vuelo, pasajero: Pasajero, asiento: Asiento, estado: str = 'pendiente') -> Reserva:
        """
        Crear una reserva con toda la lógica de negocio incluida.
        """
        # Validaciones de negocio
        if asiento.estado != 'disponible':
            raise ValueError(f"El asiento {asiento.numero} no está disponible")
        
        if asiento.avion_id != vuelo.avion_id:
            raise ValueError("El asiento no pertenece al avión del vuelo")
        
        # Verificar que el pasajero no tenga ya una reserva en este vuelo
        if ReservaRepository.exists_reserva_pasajero_vuelo(vuelo.id, pasajero.id):
            raise ValueError("El pasajero ya tiene una reserva en este vuelo")
        
        # Crear la reserva
        reserva = ReservaRepository.create(
            vuelo_id=vuelo,
            pasajero_id=pasajero,
            asiento_id=asiento,
            estado=estado,
            fecha_reserva=datetime.now(),
            precio=vuelo.precio_base,
            codigo_reserva=str(uuid.uuid4())[:8].upper()
        )
        
        # Marcar asiento como ocupado
        asiento.estado = 'ocupado'
        asiento.save()
        
        return reserva

    @staticmethod
    def crear_reserva(vuelo_id: Vuelo, pasajero_id: Pasajero, asiento_id: Asiento, estado: str, fecha_reserva, precio: float, codigo_reserva: str) -> Reserva:
        return ReservaRepository.create(vuelo_id, pasajero_id, asiento_id, estado, fecha_reserva, precio, codigo_reserva)

    @staticmethod
    def eliminar_reserva(reserva_id: int) -> bool:
        reserva = ReservaRepository.get_by_id(reserva_id)
        if not reserva:
            raise ValueError("Reserva no encontrada")
        return ReservaRepository.delete(reserva)

    @staticmethod
    def actualizar_reserva(
        reserva_id: int,
        vuelo_id: Optional[Vuelo] = None,
        pasajero_id: Optional[Pasajero] = None,
        asiento_id: Optional[Asiento] = None,
        estado: Optional[str] = None,
        fecha_reserva: Optional[str] = None,
        precio: Optional[float] = None,
        codigo_reserva: Optional[str] = None
    ) -> Reserva:
        reserva = ReservaRepository.get_by_id(reserva_id)
        if not reserva:
            raise ValueError("Reserva no encontrada")
        return ReservaRepository.update(
            reserva=reserva,
            vuelo_id=vuelo_id,
            pasajero_id=pasajero_id,
            asiento_id=asiento_id,
            estado=estado,
            fecha_reserva=fecha_reserva,
            precio=precio,
            codigo_reserva=codigo_reserva
        )


    @staticmethod
    def obtener_reserva(reserva_id: int) -> Optional[Reserva]:
        return ReservaRepository.get_by_id(reserva_id)

    @staticmethod
    def listar_reservas() -> list[Reserva]:
        return ReservaRepository.get_all()

    @staticmethod
    def buscar_por_codigo(codigo_reserva: str) -> Optional[Reserva]:
        return ReservaRepository.get_by_codigo(codigo_reserva)

    @staticmethod
    def obtener_por_pasajero(pasajero_id: int) -> list[Reserva]:
        return ReservaRepository.get_by_pasajero(pasajero_id)

    @staticmethod
    def obtener_por_vuelo(vuelo_id: int) -> List[Reserva]:
        return ReservaRepository.get_by_vuelo(vuelo_id)
    
    @staticmethod 
    def cambiar_estado_reserva(reserva_id: int, nuevo_estado: str) -> Reserva:
        """
        Cambiar estado de una reserva con validaciones de negocio.
        """
        print(nuevo_estado)
        # Validar estado
        estados_validos = ['pendiente', 'confirmada', 'cancelada']
        if nuevo_estado not in estados_validos:
            raise ValueError(f'Estado inválido. Estados válidos: {estados_validos}')
        
        reserva = ReservaRepository.get_by_id(reserva_id)
        if not reserva:
            raise ValueError("Reserva no encontrada")
        
        estado_anterior = reserva.estado
        
        # Lógica de negocio para cambios de estado
        if nuevo_estado == 'cancelada' and reserva.estado != 'cancelada':
            # Liberar asiento al cancelar
            reserva.asiento_id.estado = 'disponible'
            reserva.asiento_id.save()
            
        elif nuevo_estado in ['confirmada', 'pendiente'] and reserva.estado == 'cancelada':
            # Verificar disponibilidad al reactivar
            if reserva.asiento_id.estado != 'disponible':
                raise ValueError('El asiento ya no está disponible')
            reserva.asiento_id.estado = 'ocupado'
            reserva.asiento_id.save()
        
        # Actualizar estado de la reserva
        return ReservaRepository.update(reserva, estado=nuevo_estado)
    
    @staticmethod
    def puede_crear_boleto(reserva_id: int) -> bool:
        """
        Verificar si se puede crear un boleto para una reserva.
        """
        reserva = ReservaRepository.get_by_id(reserva_id)
        return reserva is not None and reserva.estado == 'confirmada'
    
    @staticmethod
    def obtener_reservas_por_estado(estado: str) -> List[Reserva]:
        """
        Obtener reservas por estado.
        """
        return ReservaRepository.get_by_estado(estado)
    
    @staticmethod
    def contar_reservas_vuelo(vuelo_id: int) -> int:
        """
        Contar reservas de un vuelo.
        """
        return ReservaRepository.count_reservas_vuelo(vuelo_id)

    @staticmethod
    def obtener_por_estado(estado: str) -> list[Reserva]:
        return ReservaRepository.get_by_estado(estado)
