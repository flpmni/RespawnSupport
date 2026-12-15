#Excepciones personalizadas de Respawn Support.

 
class ErrorValidacion(Exception):
    """Datos inválidos, duplicados, credenciales incorrectas u operación no permitida."""
 
 
class ErrorPermiso(Exception):
    """El perfil del usuario no tiene permiso para la acción solicitada."""
 
 
class ErrorNoEncontrado(Exception):
    """El id buscado no existe."""