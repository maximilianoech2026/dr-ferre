import re

from django.core.exceptions import ValidationError

RUT_REGEX = re.compile(r'^[0-9]{7,8}-[0-9kK]$')


def validar_rut(value: str):
    if not RUT_REGEX.match(value):
        raise ValidationError('Formato de RUT invalido. Use 12345678-9')
    return value
