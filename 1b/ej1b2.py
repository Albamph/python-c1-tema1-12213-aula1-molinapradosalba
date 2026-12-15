"""
Enunciado:
Manejo avanzado de errores HTTP con la biblioteca requests de Python.

En este ejercicio, aprenderás a:
1. Realizar peticiones a diferentes URLs que generarán distintos códigos de estado HTTP
2. Diferenciar entre varios tipos de errores HTTP (4xx, 5xx)
3. Manejar redirecciones (códigos 3xx)
4. Extraer información detallada de las respuestas de error
5. Procesar respuestas JSON con información específica sobre el estado

Tu tarea es completar la función request_with_error_handling para manejar adecuadamente
diferentes tipos de respuestas HTTP, incluyendo errores cliente (4xx), errores servidor (5xx)
y redirecciones (3xx).

Nota: El servidor httpstatuses.maor.io devuelve respuestas JSON con la siguiente estructura:

{
    "code": 404,
    "description": "Not Found"
}

Deberás comprobar que el código en el encabezado HTTP coincide con el campo "code"
en el cuerpo JSON y usar el campo "description" para proporcionar información detallada.
"""

import requests

def request_with_error_handling(url):
    """
    Realiza una petición GET a la URL proporcionada y maneja los diferentes tipos de
    respuestas HTTP que puedan ocurrir.

    Args:
        url (str): La URL a la que se realizará la petición

    Returns:
        dict: Un diccionario con la siguiente información:
            - success (bool): True si la petición fue exitosa (código 2xx), False en otro caso
            - status_code (int): El código de estado HTTP
            - is_redirect (bool): True si la respuesta es una redirección (código 3xx)
            - redirect_url (str, opcional): URL de redirección si is_redirect es True
            - error_type (str, opcional): "client_error" para 4xx, "server_error" para 5xx
            - message (str): Un mensaje descriptivo sobre el resultado de la petición
    """
    # Completa esta función para manejar diferentes tipos de respuestas HTTP
    # Debes gestionar al menos:
    # - Respuestas exitosas (códigos 2xx)
    # - Redirecciones (códigos 3xx)
    # - Errores del cliente (códigos 4xx)
    # - Errores del servidor (códigos 5xx)
    # 1. Fem la petició. allow_redirects=False evita que requests segueixi
    #    les redireccions automàticament, i així podem veure el 301
    try:
        respuesta = requests.get(url, allow_redirects=False, timeout=10)
    except requests.exceptions.ConnectionError as error:
        # No s'ha pogut connectar amb el servidor
        return {
            "success": False,
            "status_code": None,
            "is_redirect": False,
            "message": f"connection_error: {error}",
        }
    except Exception as error:
        # Qualsevol altre problema en fer la petició
        return {
            "success": False,
            "status_code": None,
            "is_redirect": False,
            "message": f"request_error: {error}",
        }

    codigo = respuesta.status_code

    # 2. Intentem llegir el JSON per obtenir la descripció
    try:
        datos = respuesta.json()
        descripcion = datos.get("description", "")
        # Comprovem que el codi del JSON coincideix amb el codi real
        if datos.get("code") != codigo:
            descripcion = f"{descripcion} (el código del cuerpo no coincide)"
    except ValueError:
        # Si la resposta no és JSON, fem servir el text estàndard del codi (p. ex. "Not Found")
        descripcion = respuesta.reason or ""

    # 3. Creem el diccionari amb els camps que hi ha sempre
    resultado = {
        "success": 200 <= codigo < 300,
        "status_code": codigo,
        "is_redirect": 300 <= codigo < 400,
        "message": f"{codigo}: {descripcion}",
    }

    # 4. Afegim els camps opcionals segons el tipus de resposta
    if 300 <= codigo < 400:
        # Redirecció: la nova adreça ve a la capçalera Location
        resultado["redirect_url"] = respuesta.headers.get("Location")
    elif 400 <= codigo < 500:
        resultado["error_type"] = "client_error"
    elif 500 <= codigo < 600:
        resultado["error_type"] = "server_error"

    return resultado


if __name__ == "__main__":
    # Puedes probar tu función con estas URLs:

    # Para probar un error 404 (Not Found)
    print("Probando URL con error 404:")
    result = request_with_error_handling("https://httpstatuses.maor.io/404")
    print(f"Resultado: {result}")

    # Para probar un error 500 (Server Error)
    print("\nProbando URL con error 500:")
    result = request_with_error_handling("https://httpstatuses.maor.io/500")
    print(f"Resultado: {result}")

    # Para probar una redirección 301 (Moved Permanently)
    print("\nProbando URL con redirección 301:")
    result = request_with_error_handling("https://httpstatuses.maor.io/301")
    print(f"Resultado: {result}")

    # Para probar una respuesta exitosa
    print("\nProbando URL con respuesta exitosa:")
    result = request_with_error_handling("https://httpstatuses.maor.io/200")
    print(f"Resultado: {result}")
