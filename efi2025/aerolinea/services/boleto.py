
from typing import Optional, List
from datetime import datetime
import uuid
from aerolinea.models import Boleto, Reserva
from aerolinea.repositories.boleto import BoletoRepository
from aerolinea.repositories.reserva import ReservaRepository


class BoletoService:
    """
    Service para manejar la lógica de negocio de Boletos
    """

    @staticmethod
    def crear_boleto_desde_reserva(reserva_id: int) -> Boleto:
        """
        Crear un boleto desde una reserva con validaciones de negocio.
        """
        # Obtener la reserva
        reserva = ReservaRepository.get_by_id(reserva_id)
        if not reserva:
            raise ValueError("La reserva especificada no existe")
        
        # Validar que la reserva esté confirmada
        if reserva.estado != 'confirmada':
            raise ValueError(f"No se puede emitir boleto. La reserva debe estar confirmada (estado actual: {reserva.estado})")
        
        # Verificar que la reserva no tenga ya un boleto
        if BoletoRepository.exists_boleto_for_reserva(reserva_id):
            raise ValueError("Esta reserva ya tiene un boleto emitido")
        
        # Crear el boleto
        return BoletoRepository.create(
            reserva_id=reserva,
            codigo_barra=str(uuid.uuid4())[:8].upper(),
            fecha_emision=datetime.now(),
            estado='emitido'
        )

    @staticmethod
    def crear_boleto(reserva_id: Reserva, codigo_barra: str, fecha_emision, estado: str) -> Boleto:
        return BoletoRepository.create(reserva_id, codigo_barra, fecha_emision, estado)

    @staticmethod
    def eliminar_boleto(boleto_id: int) -> bool:
        boleto = BoletoRepository.get_by_id(boleto_id)
        if not boleto:
            raise ValueError("Boleto no encontrado")
        return BoletoRepository.delete(boleto_id)

    @staticmethod
    def actualizar_boleto(
        boleto_id: int,
        reserva_id: Optional[Reserva] = None,
        codigo_barra: Optional[str] = None,
        fecha_emision: Optional[str] = None,
        estado: Optional[str] = None
    ) -> Boleto:
        boleto = BoletoRepository.get_by_id(boleto_id)
        if not boleto:
            raise ValueError("Boleto no encontrado")
        return BoletoRepository.update(
            boleto=boleto,
            reserva_id=reserva_id,
            codigo_barra=codigo_barra,
            fecha_emision=fecha_emision,
            estado=estado
        )

    @staticmethod
    def obtener_boleto(boleto_id: int) -> Optional[Boleto]:
        return BoletoRepository.get_by_id(boleto_id)

    @staticmethod
    def listar_boletos() -> list[Boleto]:
        return BoletoRepository.get_all()

    @staticmethod
    def buscar_por_codigo(codigo_barra: str) -> Optional[Boleto]:
        return BoletoRepository.get_by_codigo(codigo_barra)

    @staticmethod
    def obtener_por_reserva(reserva_id: int) -> list[Boleto]:
        return BoletoRepository.get_by_reserva(reserva_id)

    @staticmethod
    def obtener_por_estado(estado: str) -> list[Boleto]:
        return BoletoRepository.get_by_estado(estado)

    @staticmethod
    def obtener_reservas_sin_boleto():
        """
        Obtener reservas confirmadas que aún no tienen boleto generado
        """
        from aerolinea.models import Reserva
        
        # Obtener todas las reservas confirmadas
        reservas_confirmadas = Reserva.objects.filter(estado='confirmada')
        
        # Obtener IDs de reservas que ya tienen boleto
        reservas_con_boleto = []
        for boleto in BoletoRepository.get_all():
            reservas_con_boleto.append(boleto.reserva_id.id)
        
        # Filtrar reservas que no tienen boleto
        reservas_sin_boleto = []
        for reserva in reservas_confirmadas:
            if reserva.id not in reservas_con_boleto:
                reservas_sin_boleto.append(reserva)
        
        return reservas_sin_boleto
