from typing import Optional

from aerolinea.models import Avion


class AvionRepository:

    @staticmethod
    def create(
        modelo: str, 
        capacidad: int,
        filas: int,
        columnas: int
    ) -> Avion:
        return Avion.objects.create(
            modelo=modelo,
            capacidad=capacidad,
            filas=filas,
            columnas=columnas
        )


    @staticmethod
    def delete(avion_id) -> bool:
        try:
            avion = Avion.objects.get(id=avion_id)
            avion.delete()
            return True
        except Avion.DoesNotExist:
            raise ValueError("El avion no existe")
   
   
    @staticmethod
    def update(avion: Avion, modelo: str = None, capacidad: int = None, filas: int = None, columnas: int = None) -> Avion:
        if modelo is not None:
            avion.modelo = modelo
        if capacidad is not None:
            avion.capacidad = capacidad
        if filas is not None:
            avion.filas = filas
        if columnas is not None:
            avion.columnas = columnas
        avion.save()

        return avion


    @staticmethod
    def get_all() -> list[Avion]:
        return Avion.objects.all()
    
    
    @staticmethod
    def get_by_id(avion_id: int) -> Optional[Avion]:
        """
        Obtener un avión mediante su id.
        """
        try:
            return Avion.objects.get(id=avion_id)
        except Avion.DoesNotExist:
            return None    

    
    @staticmethod
    def search_by_modelo(modelo: str) -> list[Avion]:
        return Avion.objects.filter(modelo__icontains=modelo)


    @staticmethod
    def filter_by_capacidad_range(min_capacidad: int, max_capacidad: int) -> list[Avion]:
        return Avion.objects.filter(capacidad__range=(min_capacidad, max_capacidad))

    