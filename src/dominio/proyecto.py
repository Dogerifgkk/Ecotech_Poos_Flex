# dominio/proyecto.py
from datetime import date

from empleado import Empleado


class Proyecto:
    """Proyecto de EcoTech. Se relaciona con Empleado de muchos a muchos (0..* — 0..*)."""
    MIN_NOMBRE = 2
    MAX_NOMBRE = 100
    MAX_DESCRIPCION = 255
    ACTIVO = "activo"
    CERRADO = "cerrado"
    ESTADOS = (ACTIVO, CERRADO)

    def __init__(self, nombre, descripcion="", fecha_inicio=None, id=None, estado=ACTIVO):
        self.id = id
        self.nombre = nombre                          # pasa por el setter (valida)
        self.descripcion = descripcion                # pasa por el setter (valida)
        self.fecha_inicio = fecha_inicio or date.today()
        self.estado = estado                          # pasa por el setter (valida)
        self._empleados = []                          # lista interna (privada)

    # ---------- validadores reutilizables ----------
    @staticmethod
    def validar_nombre(nombre):
        if not isinstance(nombre, str):
            raise ValueError("El nombre del proyecto debe ser texto.")
        nombre = " ".join(nombre.split())
        if not (Proyecto.MIN_NOMBRE <= len(nombre) <= Proyecto.MAX_NOMBRE):
            raise ValueError(
                f"El nombre del proyecto debe tener entre {Proyecto.MIN_NOMBRE} "
                f"y {Proyecto.MAX_NOMBRE} caracteres.")
        return nombre

    @staticmethod
    def validar_descripcion(descripcion):
        if not isinstance(descripcion, str):
            raise ValueError("La descripción debe ser texto.")
        descripcion = " ".join(descripcion.split())
        if len(descripcion) > Proyecto.MAX_DESCRIPCION:
            raise ValueError(
                f"La descripción admite hasta {Proyecto.MAX_DESCRIPCION} caracteres.")
        return descripcion

    # ---------- propiedades ----------
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = self.validar_descripcion(valor)

    @property
    def fecha_inicio(self):
        return self._fecha_inicio

    @fecha_inicio.setter
    def fecha_inicio(self, valor):
        self._fecha_inicio = Empleado.validar_fecha(valor)

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        if valor not in self.ESTADOS:
            raise ValueError("Estado de proyecto no válido.")
        self._estado = valor

    @property
    def esta_cerrado(self):
        return self._estado == self.CERRADO

    @property
    def empleados(self):
        return list(self._empleados)                  # copia: no se modifica desde afuera

    # ---------- relación con Empleado (los dos lados quedan sincronizados) ----------
    def agregar_empleado(self, empleado: Empleado):
        if empleado not in self._empleados:           # evita duplicados
            self._empleados.append(empleado)
        empleado._registrar_proyecto(self)

    def quitar_empleado(self, empleado: Empleado):
        if empleado in self._empleados:
            self._empleados.remove(empleado)
        empleado._quitar_proyecto(self)

    def obtener_datos(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "fecha_inicio": self.fecha_inicio.isoformat(),
            "estado": self.estado,
            "total_empleados": len(self._empleados),
        }
