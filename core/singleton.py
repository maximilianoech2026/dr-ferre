from django.conf import settings


class ConfiguracionGlobal:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.iva_rate = settings.IVA_RATE
        return cls._instance

    def obtener_iva(self):
        return self.iva_rate
