
ESTADOS = ("Pendiente", "En proceso", "Resuelta", "Cerrada")
 
# Únicas transiciones permitidas. Cerrada es un estado final.
_TRANSICIONES_PERMITIDAS = frozenset(
    {
        ("Pendiente", "En proceso"),
        ("En proceso", "Resuelta"),
        ("Resuelta", "Cerrada"),
        ("Resuelta", "En proceso"),
    }
)
 
 
class FlujoEstados: 
    def puede_cambiar(self, actual, nuevo):
        return (actual, nuevo) in _TRANSICIONES_PERMITIDAS
 