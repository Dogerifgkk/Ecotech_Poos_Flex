# dominio/registro_tiempo.py
from datetime import date

from dominio.proyecto import Proyecto
from empleado import Empleado


class RegistroTiempo:
    """Horas trabajadas por un empleado en un proyecto en una fecha."""
    MAX_HORAS = 24
    MAX_DESCRIPCION = 255
    MAX_MOTIVO = 255
    PENDIENTE = "pendiente"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"
    ESTADOS = (PENDIENTE, APROBADO, RECHAZADO)

    def __init__(self, fecha, horas, descripcion="", proyecto=None, id=None,
                 estado=PENDIENTE, motivo_rechazo="", id_empleado=None,
                 revisado_por=None, fecha_revision=None):
        self.id = id
        self.id_empleado = id_empleado
        self.fecha = fecha                    # pasa por el setter (valida)
        self.horas = horas                    # pasa por el setter (valida)
        self.descripcion = descripcion        # pasa por el setter (valida)
        self.proyecto = proyecto              # pasa por el setter (valida)
        self.estado = estado                  # pasa por el setter (valida)
        self.motivo_rechazo = motivo_rechazo
        self.revisado_por = revisado_por
        self.fecha_revision = fecha_revision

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

    @staticmethod
    def validar_motivo(motivo):
        if not isinstance(motivo, str):
            raise ValueError("El motivo debe ser texto.")
        motivo = " ".join(motivo.split())
        if not motivo:
            raise ValueError("El motivo del rechazo es obligatorio.")
        if len(motivo) > RegistroTiempo.MAX_MOTIVO:
            raise ValueError(
                f"El motivo admite hasta {RegistroTiempo.MAX_MOTIVO} caracteres.")
        return motivo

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

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        if valor not in self.ESTADOS:
            raise ValueError("Estado de registro no válido.")
        self._estado = valor

    # ---------- transiciones de estado (cada una valida antes de cambiar) ----------
    def aprobar(self, revisor_id, fecha_revision):
        if self.estado != self.PENDIENTE:
            raise ValueError("Solo se aprueban registros pendientes.")
        self.estado = self.APROBADO
        self.motivo_rechazo = ""
        self.revisado_por = revisor_id
        self.fecha_revision = fecha_revision

    def rechazar(self, motivo, revisor_id, fecha_revision):
        if self.estado != self.PENDIENTE:
            raise ValueError("Solo se rechazan registros pendientes.")
        self.motivo_rechazo = self.validar_motivo(motivo)
        self.estado = self.RECHAZADO
        self.revisado_por = revisor_id
        self.fecha_revision = fecha_revision

    def corregir(self, fecha, horas, descripcion):
        if self.estado != self.RECHAZADO:
            raise ValueError("Solo se corrigen registros rechazados.")
        nueva_fecha = self.validar_fecha(fecha)
        nuevas_horas = self.validar_horas(horas)
        nueva_descripcion = self.validar_descripcion(descripcion)
        self.fecha = nueva_fecha
        self.horas = nuevas_horas
        self.descripcion = nueva_descripcion
        self.estado = self.PENDIENTE          # el reenvío vuelve a pendiente
        self.motivo_rechazo = ""
        self.revisado_por = None
        self.fecha_revision = None

    def obtener_horas(self):
        return self.horas

    def obtener_datos(self):
        return {
            "id": self.id,
            "fecha": self.fecha.isoformat(),
            "horas": self.horas,
            "descripcion": self.descripcion,
            "proyecto": self.proyecto.nombre,
            "estado": self.estado,
            "motivo_rechazo": self.motivo_rechazo,
        }
