"""Actualización diaria: descarga los últimos días, guarda la previsión de hoy y recalcula la web.
Uso: python actualizar.py      (ejecutar una vez al día, por ejemplo a las 9:00)"""
import sys, fetch, build

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "update"]
    fetch.main()
    build.main()
