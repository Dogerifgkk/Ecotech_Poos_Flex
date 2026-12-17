# dominio/registro_tiempo.py
from datetime import date

from dominio.proyecto import Proyecto
from empleado import Empleado


class RegistroTiempo:
    """Horas trabajadas por un empleado en un proyecto en una fecha."""
    MAX_HORAS = 24
    MAX_DESCRIPCION = 255

    def __init__(self, fecha, horas, descripcion="", proyecto=None, id=None):
        self.id = id
        self.fecha = fecha                    # pasa por el setter (valida)
        self.horas = horas                    # pasa por el setter (valida)
        self.descripcion = descripcion        # pasa por el setter (valida)
        self.proyecto = proyecto              # pasa por el setter (valida)

    # ---------- validadores reutilizables ----------
    @staticmethod
    def validar_fecha(fecha):
        fecha = Empleado.validar_fecha(fecha)
        if fecha > date.today():
            raise ValueError("La fecha no puede ser futura.")
        return fecha

    @staticmethod
    def validar_horas(horas):
        if isinstance(horas, bool):
            raise ValueError("Las horas deben ser un número.")
        try:
            horas = float(horas)
        except (TypeError, ValueError):
            raise ValueError("Las horas deben ser un número.") from None
        if horas != horas or not (0 < horas <= RegistroTiempo.MAX_HORAS):
            raise ValueError(
                f"Las horas deben ser mayores que 0 y como máximo {RegistroTiempo.MAX_HORAS}.")
        return horas

    @staticmethod
    def validar_descripcion(descripcion):
        if not isinstance(descripcion, str):
            raise ValueError("La descripción debe ser texto.")
        descripcion = " ".join(descripcion.split())
        if len(descripcion) > RegistroTiempo.MAX_DESCRIPCION:
            raise ValueError(
                f"La descripción admite hasta {RegistroTiempo.MAX_DESCRIPCION} caracteres.")
        return descripcion

    # ---------- propiedades ----------
    @property
    def fecha(self):
        return self._fecha

    @fecha.setter
    def fecha(self, valor):
        self._fecha = self.validar_fecha(valor)

    @property
    def horas(self):
        return self._horas

    @horas.setter
    def horas(self, valor):
        self._horas = self.validar_horas(valor)

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = self.validar_descripcion(valor)

    @property
    def proyecto(self):
        return self._proyecto

    @proyecto.setter
    def proyecto(self, valor):
        if not isinstance(valor, Proyecto):
            raise ValueError("El registro debe pertenecer a un Proyecto.")
        self._proyecto = valor

    def obtener_horas(self):
        return self.horas

    def obtener_datos(self):
        return {
            "id": self.id,
            "fecha": self.fecha.isoformat(),
            "horas": self.horas,
            "descripcion": self.descripcion,
            "proyecto": self.proyecto.nombre,
        }
