import os
import time
from pathlib import Path

TMP_DIR = "/home/abarcia/prestamos-despliegue/prestamos-backend/media/tmp"
TIEMPO_LIMITE_SEGUNDOS = 3600
def borrar_archivos_viejos(directorio, limite):
    ahora = time.time()

    for archivo in Path(directorio).glob("*"):
        if archivo.is_file():
            tiempo_modificado = archivo.stat().st_mtime
            if ahora - tiempo_modificado > limite:
                try:
                    archivo.unlink()
                    print(f"Eliminado: {archivo}")
                except Exception as e:
                    print(f"Error eliminando {archivo}: {e}")

if __name__ == "__main__":
    if os.path.exists(TMP_DIR):
        borrar_archivos_viejos(TMP_DIR, TIEMPO_LIMITE_SEGUNDOS)
    else:
        print(f"Directorio no encontrado: {TMP_DIR}")
