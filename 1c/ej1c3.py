"""
Enunciado:
Este ejercicio introduce el uso de clases y programación orientada a objetos (POO)
para modelar y procesar datos de una API pública.

Utilizaremos la API de GBFS (General Bikeshare Feed Specification) del sistema de
bicicletas compartidas de Barcelona para consultar el estado en tiempo real de las estaciones,
modelando los datos obtenidos como objetos Python.

Tareas:
1. Completar la implementación de las clases que representan los diferentes elementos
   del sistema (estación, estado, tipos de bicicletas disponibles)
2. Implementar un cliente que consulte la API y transforme los datos JSON en objetos Python
3. Añadir métodos para analizar la disponibilidad de bicicletas en las estaciones

Esta práctica refuerza conceptos de POO en Python como:
- Uso de enumeraciones (Enum)
- Uso de dataclasses para modelos de datos
- Diseño orientado a objetos
- Transformación de datos JSON a objetos Python
- Manejo de errores y excepciones
"""

import requests
import enum
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from datetime import datetime


class StationStatus(enum.Enum):
    """
    Enumeración que representa los posibles estados de una estación.
    """
    # Estats possibles d'una estació segons l'API
    IN_SERVICE = "IN_SERVICE"
    MAINTENANCE = "MAINTENANCE"
    PLANNED = "PLANNED"
    CLOSED = "CLOSED"


@dataclass
class VehicleType:
    """
    Clase que representa un tipo de vehículo y su cantidad disponible.
    """
    # Tipus de bicicleta (per exemple "BOOST" o "ICONIC")
    vehicle_type_id: str
    # Quantitat de bicicletes d'aquest tipus disponibles
    count: int


class StationStatusInfo:
    """
    Clase que representa el estado de una estación de bicicletas compartidas.
    
    Atributos:
        station_id: Identificador único de la estación
        status: Estado actual de la estación (enum StationStatus)
        num_bikes_available: Número total de bicicletas disponibles
        num_bikes_disabled: Número de bicicletas fuera de servicio
        num_docks_available: Número de anclajes disponibles
        is_renting: Indica si la estación permite alquilar bicicletas
        is_returning: Indica si la estación permite devolver bicicletas
        last_reported: Timestamp del último reporte de estado
        vehicle_types: Lista de tipos de vehículos disponibles
    """
    
    def __init__(self, station_data):
        """
        Inicializa una instancia de StationStatusInfo a partir de los datos
        de la estación proporcionados por la API.
        
        Args:
            station_data: Diccionario con los datos de la estación obtenidos de la API
        """
        # Copiem les dades del diccionari als atributs de l'objecte
        self.station_id = station_data.get("station_id")
        self.num_bikes_available = station_data.get("num_bikes_available", 0)
        self.num_bikes_disabled = station_data.get("num_bikes_disabled", 0)
        self.num_docks_available = station_data.get("num_docks_available", 0)
        self.is_renting = station_data.get("is_renting", False)
        self.is_returning = station_data.get("is_returning", False)
        self.last_reported = station_data.get("last_reported")

        # Convertim el text de l'estat ("IN_SERVICE") en un valor de l'enum
        try:
            self.status = StationStatus(station_data.get("status"))
        except ValueError:
            # Si l'API envia un estat que no coneixem, el deixem a None
            self.status = None

        # Convertim cada tipus de bicicleta del JSON en un objecte VehicleType
        self.vehicle_types = [
            VehicleType(
                vehicle_type_id=tipo["vehicle_type_id"],
                count=tipo["count"],
            )
            for tipo in station_data.get("vehicle_types_available", [])
        ]
    
    @property
    def is_operational(self) -> bool:
        """
        Indica si la estación está completamente operativa
        (en servicio y permite alquilar y devolver bicicletas)
        
        Returns:
            bool: True si la estación está operativa, False en caso contrario
        """
        # Ha d'estar en servei I permetre agafar I retornar bicicletes
        return (
            self.status == StationStatus.IN_SERVICE
            and self.is_renting
            and self.is_returning
        )
    
    def get_available_bikes_by_type(self) -> Dict[str, int]:
        """
        Devuelve un diccionario con la cantidad de bicicletas disponibles por tipo.
        
        Returns:
            Dict[str, int]: Diccionario donde la clave es el tipo de bicicleta
                            y el valor es la cantidad disponible
        """
        # Creem un diccionari {tipus: quantitat}, per exemple {"BOOST": 3, "ICONIC": 9}
        return {tipo.vehicle_type_id: tipo.count for tipo in self.vehicle_types}
    
    def __str__(self) -> str:
        """
        Devuelve una representación en string de la estación con su estado actual.
        
        Returns:
            str: Representación en texto del estado de la estación
        """
        # Si l'estat és conegut, en mostrem el nom; si no, "UNKNOWN"
        estado = self.status.name if self.status else "UNKNOWN"
        return (
            f"Estación {self.station_id} [{estado}] - "
            f"Bicicletas disponibles: {self.num_bikes_available}, "
            f"Anclajes libres: {self.num_docks_available}"
        )


class BarcelonaBikingClient:
    """
    Cliente para consultar el estado de las estaciones de bicicletas de Barcelona.
    """
    
    def __init__(self):
        """
        Inicializa el cliente con la URL base de la API.
        """
        self.base_url = "https://barcelona.publicbikesystem.net/customer/gbfs/v2/en"
        self.station_status_url = f"{self.base_url}/station_status"
    
    def get_stations_status(self) -> Tuple[List[StationStatusInfo], Optional[datetime]]:
        """
        Obtiene el estado actual de todas las estaciones de bicicletas.
        
        Returns:
            Tuple[List[StationStatusInfo], Optional[datetime]]:
                - Lista de objetos StationStatusInfo, uno por cada estación
                - Timestamp de la última actualización de los datos, o None si hay error
        """
        try:
            # Fem la petició (sense timeout: el test comprova que només hi passem la URL)
            respuesta = requests.get(self.station_status_url)

            if respuesta.status_code != 200:
                return [], None

            datos = respuesta.json()

            # Convertim cada estació del JSON en un objecte StationStatusInfo
            estaciones = [
                StationStatusInfo(estacion)
                for estacion in datos["data"]["stations"]
            ]

            # Retornem la llista d'estacions i el moment de l'última actualització
            return estaciones, datos.get("last_updated")
        except (requests.exceptions.RequestException, ValueError, KeyError, TypeError):
            # Si hi ha qualsevol error, llista buida i None
            return [], None
    
    def find_station_by_id(self, station_id: str) -> Optional[StationStatusInfo]:
        """
        Busca una estación específica por su ID.
        
        Args:
            station_id: ID de la estación a buscar
            
        Returns:
            Optional[StationStatusInfo]: Objeto con la información de la estación,
                                         o None si no se encuentra
        """
        # Obtenim totes les estacions (el "_" vol dir que no ens interessa el timestamp)
        estaciones, _ = self.get_stations_status()

        # Busquem l'estació amb aquest ID
        for estacion in estaciones:
            if estacion.station_id == station_id:
                return estacion

        return None
    
    def get_operational_stations(self) -> List[StationStatusInfo]:
        """
        Obtiene la lista de estaciones que están completamente operativas.
        
        Returns:
            List[StationStatusInfo]: Lista de estaciones operativas
        """
        estaciones, _ = self.get_stations_status()
        # Ens quedem només amb les estacions operatives
        return [estacion for estacion in estaciones if estacion.is_operational]
    
    def get_stations_with_available_bikes(self, min_bikes: int = 1) -> List[StationStatusInfo]:
        """
        Obtiene la lista de estaciones que tienen al menos min_bikes disponibles.
        
        Args:
            min_bikes: Número mínimo de bicicletas requeridas (por defecto 1)
            
        Returns:
            List[StationStatusInfo]: Lista de estaciones con bicicletas disponibles
        """
        estaciones, _ = self.get_stations_status()
        # Ens quedem amb les estacions que tenen com a mínim min_bikes bicicletes
        return [
            estacion for estacion in estaciones
            if estacion.num_bikes_available >= min_bikes
        ]


if __name__ == "__main__":
    # Ejemplo de uso del cliente
    client = BarcelonaBikingClient()
    
    # Obtener el estado de todas las estaciones
    stations, last_updated = client.get_stations_status()
    
    if stations:
        # Mostrar información sobre el conjunto de datos
        print(f"Datos actualizados: {datetime.fromtimestamp(last_updated) if last_updated else 'Desconocido'}")
        print(f"Total de estaciones: {len(stations)}")
        
        # Mostrar estaciones operativas
        operational = client.get_operational_stations()
        print(f"\nEstaciones operativas: {len(operational)} de {len(stations)}")
        
        # Mostrar estaciones con bicicletas disponibles
        with_bikes = client.get_stations_with_available_bikes(min_bikes=5)
        print(f"\nEstaciones con al menos 5 bicicletas: {len(with_bikes)}")
        
        # Mostrar detalles de algunas estaciones
        if stations:
            print("\nDetalle de algunas estaciones:")
            for station in stations[:3]:  # Mostrar solo las primeras 3
                print(f"\n{station}")
                bikes_by_type = station.get_available_bikes_by_type()
                for bike_type, count in bikes_by_type.items():
                    print(f"  - {bike_type}: {count} disponibles")
    else:
        print("No se pudieron obtener los datos de las estaciones.")
