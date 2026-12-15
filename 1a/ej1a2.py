"""
Enunciado:
Continuando con la biblioteca requests de Python.
En este ejercicio, aprenderás a trabajar con respuestas en formato JSON.

En este ejercicio, aprenderás a:
1. Realizar una petición GET a una API pública
2. Interpretar una respuesta en formato JSON
3. Extraer información específica de un objeto JSON

Tu tarea es completar la función indicada para realizar una consulta a la API
de ipify.org usando el formato JSON, que es más estructurado que el texto plano.
"""

import requests

def get_user_ip_json():
    """
    Realiza una petición GET a api.ipify.org para obtener la dirección IP pública
    en formato JSON.

    Returns:
        str: La dirección IP si la petición es exitosa
        None: Si ocurre un error en la petición
    """
    # Completa esta función para:
    # 1. Realizar una petición GET a la URL https://api.ipify.org?format=json
    # 2. Verificar si la petición fue exitosa (código 200)
    # 3. Convertir la respuesta a formato JSON
    # 4. Extraer y devolver la IP del campo "ip" del objeto JSON
    # 5. Devolver None si hay algún error
    try:
        # Demanem la IP en format JSON afegint ?format=json a l'adreça
        respuesta = requests.get("https://api.ipify.org?format=json", timeout=10)

        if respuesta.status_code == 200:
            # .json() converteix la resposta en un diccionari de Python
            datos = respuesta.json()
            # Agafem el valor de la clau "ip"
            return datos["ip"]

        # Si el codi no és 200, alguna cosa ha fallat
        return None
    except Exception:
        # Si hi ha un error de connexió (o qualsevol altre), retornem None
        return None

def get_response_info():
    """
    Obtiene información adicional sobre la respuesta HTTP al consultar la API.
    
    Returns:
        dict: Diccionario con información de la respuesta (tipo de contenido,
              tiempo de respuesta, tamaño de la respuesta)
        None: Si ocurre un error en la petición
    """
    # Completa esta función para:
    # 1. Realizar una petición GET a la URL https://api.ipify.org?format=json
    # 2. Verificar si la petición fue exitosa (código 200)
    # 3. Crear y devolver un diccionario con:
    #    - 'content_type': El tipo de contenido de la respuesta
    #    - 'elapsed_time': El tiempo que tardó la petición (en milisegundos)
    #    - 'response_size': El tamaño de la respuesta en bytes
    # 4. Devolver None si hay algún error
    try:
        respuesta = requests.get("https://api.ipify.org?format=json", timeout=10)

        if respuesta.status_code == 200:
            # Construïm un diccionari amb la informació de la resposta
            return {
                # Tipus de contingut (ve a les capçaleres de la resposta)
                "content_type": respuesta.headers["Content-Type"],
                # Temps que ha tardat la petició, passat de segons a mil·lisegons
                "elapsed_time": respuesta.elapsed.total_seconds() * 1000,
                # Mida de la resposta en bytes
                "response_size": len(respuesta.content),
            }

        return None
    except Exception:
        return None

if __name__ == "__main__":
    # Ejemplo de uso de las funciones
    ip = get_user_ip_json()
    if ip:
        print(f"Tu dirección IP pública es: {ip}")
        
        # Mostrar información adicional de la respuesta
        info = get_response_info()
        if info:
            print("\nInformación de la respuesta:")
            print(f"Tipo de contenido: {info['content_type']}")
            print(f"Tiempo de respuesta: {info['elapsed_time']} ms")
            print(f"Tamaño de la respuesta: {info['response_size']} bytes")
    else:
        print("No se pudo obtener la dirección IP")
