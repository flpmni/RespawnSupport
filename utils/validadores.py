from utils.excepciones import ErrorValidacion


def texto_obligatorio(valor):
    if not isinstance(valor, str) or not valor.strip():
        raise ErrorValidacion("El texto es obligatorio.")
    return valor.strip()


def entero_positivo(valor):
    mensaje = "Ingresa un número entero mayor que cero."

    if isinstance(valor, bool) or not isinstance(valor, (int, str)):
        raise ErrorValidacion(mensaje)

    try:
        numero = int(valor)
    except ValueError:
        raise ErrorValidacion(mensaje) from None

    if numero <= 0:
        raise ErrorValidacion(mensaje)
    return numero
