import re
from django.core.exceptions import ValidationError


def validar_rut(rut):
    if not rut:
        raise ValidationError('Debe ingresar un RUT.')

    rut = rut.strip().upper()
    if not re.fullmatch(r'(?:[0-9]{1,8}-?[0-9K]|[0-9]{1,2}\.[0-9]{3}\.[0-9]{3}-[0-9K])', rut):
        raise ValidationError('RUT no valido.')
    rut = rut.replace('.', '').replace('-', '')

    if len(rut) < 2 or len(rut) > 9:
        raise ValidationError('RUT no valido.')

    cuerpo = rut[:-1].lstrip('0')
    dv = rut[-1]

    if not cuerpo or not cuerpo.isdigit() or not cuerpo.isascii():
        raise ValidationError('RUT no valido.')

    suma = 0
    factor = 2

    for numero in reversed(cuerpo):
        suma += int(numero) * factor
        factor += 1

        if factor > 7:
            factor = 2

    resultado = 11 - (suma % 11)

    if resultado == 11:
        resultado = '0'
    elif resultado == 10:
        resultado = 'K'
    else:
        resultado = str(resultado)

    if dv != resultado:
        raise ValidationError('RUT no valido.')

    return cuerpo + '-' + dv
