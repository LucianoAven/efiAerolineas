
from typing import Optional, List
from aerolinea.models import Avion, Asiento
from aerolinea.repositories.avion import AvionRepository


class AvionService:
    """
    Service simple para gestionar aviones.
    """

    @staticmethod
    def crear_avion(
        modelo: str,
        capacidad: int,
        filas: int,
        columnas: int
    ) -> Avion:
        # Crear el avión
        avion = AvionRepository.create(
            modelo=modelo,
            capacidad=capacidad,
            filas=filas,
            columnas=columnas
        )
        
        # Generar asientos automáticamente
        AvionService._generar_asientos(avion)
        
        return avion

    @staticmethod
    def eliminar_avion(avion_id: int) -> bool:
        avion = AvionRepository.get_by_id(avion_id)
        if not avion:
            raise ValueError("Avión no encontrado")
        return AvionRepository.delete(avion_id)

    @staticmethod
    def actualizar_avion(
        avion_id: int,
        modelo: str = None,
        capacidad: int = None,
        filas: int = None,
        columnas: int = None
    ) -> Avion:
        avion = AvionRepository.get_by_id(avion_id)
        if not avion:
            raise ValueError("Avión no encontrado")

        # Verificar si cambió la configuración de asientos
        filas_cambio = filas is not None and filas != avion.filas
        columnas_cambio = columnas is not None and columnas != avion.columnas
        
        # Actualizar el avión
        avion_actualizado = AvionRepository.update(
            avion=avion,
            modelo=modelo,
            capacidad=capacidad,
            filas=filas,
            columnas=columnas
        )
        
        # Si cambió la configuración de asientos, regenerar
        if filas_cambio or columnas_cambio:
            # Eliminar asientos existentes
            Asiento.objects.filter(avion_id=avion_actualizado).delete()
            # Generar nuevos asientos
            AvionService._generar_asientos(avion_actualizado)
        
        return avion_actualizado

    @staticmethod
    def obtener_avion(avion_id: int) -> Optional[Avion]:
        return AvionRepository.get_by_id(avion_id)

    @staticmethod
    def listar_aviones() -> list[Avion]:
        return AvionRepository.get_all()

    @staticmethod
    def buscar_por_modelo(modelo: str) -> list[Avion]:
        return AvionRepository.search_by_modelo(modelo)

    @staticmethod
    def filtrar_por_rango_capacidad(min_capacidad: int, max_capacidad: int) -> list[Avion]:
        return AvionRepository.filter_by_capacidad_range(min_capacidad, max_capacidad)

    @staticmethod
    def _generar_asientos(avion: Avion) -> None:
        """
        Genera automáticamente los asientos para un avión basándose en sus filas y columnas.
        """
        # Definir las columnas disponibles (A, B, C, D, E, F, etc.)
        columnas_disponibles = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
        
        numero_asiento = 1
        
        for fila in range(1, avion.filas + 1):
            for col_index in range(avion.columnas):
                if col_index < len(columnas_disponibles):
                    columna_letra = columnas_disponibles[col_index]
                    
                    # Determinar tipo de asiento (económico por defecto)
                    tipo_asiento = 'economico'
                    if fila <= 3:  # Primeras 3 filas como ejecutivo
                        tipo_asiento = 'ejecutivo'
                    elif fila <= 6:  # Filas 4-6 como premium
                        tipo_asiento = 'premium'
                    
                    # Crear el asiento
                    Asiento.objects.create(
                        avion_id=avion,
                        numero=numero_asiento,
                        fila=str(fila) + columna_letra,
                        columna=columna_letra,
                        tipo=tipo_asiento,
                        estado='disponible'
                    )
                    
                    numero_asiento += 1

