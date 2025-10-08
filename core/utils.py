import random
import string


def generar_codigo(prefix: str = '') -> str:
    base = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{prefix}{base}"

def generar_desafio_aritmetico():
    a = random.randint(1, 9)
    b = random.randint(1, 9)
    return a, b, a + b
