def validar_cedula(cedula):
    """
    Valida una cédula ecuatoriana.

    Args:
        cedula (str): Número de cédula ecuatoriana (10 dígitos).

    Returns:
        bool: True si la cédula es válida, False en caso contrario.
    """
    if (len(cedula) != 10 and len(cedula) != 13) or not cedula.isdigit():
        return False
    if cedula[10:] != '001' and len(cedula) == 13:
        return False
    provincia = int(cedula[:2])
    if provincia < 1 or provincia > 24:
        return False

    tercer_digito = int(cedula[2])
    if tercer_digito >= 6:
        return False

    coeficientes = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    suma = 0

    for i in range(9):
        valor = int(cedula[i]) * coeficientes[i]
        if valor > 9:
            valor -= 9
        suma += valor

    # Obtener el dígito verificador
    digito_verificador = int(cedula[9])
    modulo = suma % 10
    digito_calculado = 10 - modulo if modulo != 0 else 0

    return digito_calculado == digito_verificador
