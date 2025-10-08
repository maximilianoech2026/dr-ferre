class SIIAdapter:
    """Simula adaptador para integracion futura con SII."""

    def enviar_documento(self, orden):
        # Simulacion simple: no hay integracion real
        return {
            'orden': orden.codigo,
            'estado': 'EN_COLA',
        }
