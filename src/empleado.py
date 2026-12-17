# Class Empleado
from datetime import date, datetime


class Empleado:
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80
    MIN_CORREO = 5
    MAX_CORREO = 150
    MAX_DIRECCION = 150
    MIN_DIGITOS_TELEFONO = 8
    MAX_DIGITOS_TELEFONO = 15

    def __init__(self, nombre, correo, id=None, direccion="",
                 telefono="", fecha_inicio_contrato=None, salario=0.0):
        self.id = id
        self.nombre = nombre                  # pasa por el setter (valida)
        self.correo = correo                  # pasa por el setter (valida)
        self.direccion = direccion            # pasa por el setter (valida)
        self.telefono = telefono              # pasa por el setter (valida)
        self.fecha_inicio_contrato = fecha_inicio_contrato or date.today()
        self.salario = salario                # pasa por el setter (valida)
        self.departamento = None              # pasa por el setter (valida)
        self._proyectos = []                  # relación muchos a muchos con Proyecto
        self._registros = []                  # horas trabajadas (RegistroTiempo)

    # ---------- validadores reutilizables (también los usa la consola) ----------
    @staticmethod
    def validar_nombre(nombre):
        if not isinstance(nombre, str):
            raise ValueError("El nombre debe ser texto.")
        nombre = " ".join(nombre.split()).title()   # normaliza espacios y mayúsculas
        if not (Empleado.MIN_NOMBRE <= len(nombre) <= Empleado.MAX_NOMBRE):
            raise ValueError(
                f"El nombre debe tener entre {Empleado.MIN_NOMBRE} "
                f"y {Empleado.MAX_NOMBRE} caracteres."
            )
        return nombre

    @staticmethod
    def validar_correo(correo):
        if not isinstance(correo, str):
            raise ValueError("El correo debe ser texto.")
        correo = correo.strip().lower()
        if not (Empleado.MIN_CORREO <= len(correo) <= Empleado.MAX_CORREO):
            raise ValueError(
                f"El correo debe tener entre {Empleado.MIN_CORREO} "
                f"y {Empleado.MAX_CORREO} caracteres."
            )
        partes = correo.split("@")
        if (len(partes) != 2 or not partes[0] or "." not in partes[1]
                or partes[1].startswith(".") or partes[1].endswith(".")
                or " " in correo):
            raise ValueError("El correo requiere usuario y dominio (ej: ana@ecotech.cl).")
        return correo

    @staticmethod
    def validar_direccion(direccion):
        if not isinstance(direccion, str):
            raise ValueError("La dirección debe ser texto.")
        direccion = " ".join(direccion.split())
        if len(direccion) > Empleado.MAX_DIRECCION:
            raise ValueError(
                f"La dirección admite hasta {Empleado.MAX_DIRECCION} caracteres.")
        return direccion

    @staticmethod
    def validar_telefono(telefono):
        """Vacío es válido (dato opcional). Si trae valor: dígitos, espacios, + - ( )."""
        if not isinstance(telefono, str):
            raise ValueError("El teléfono debe ser texto.")
        telefono = " ".join(telefono.split())
        if not telefono:
            return ""
        if any(not (c.isdigit() or c in "+-() ") for c in telefono):
            raise ValueError("El teléfono solo admite números, espacios, + - ( ).")
        digitos = sum(c.isdigit() for c in telefono)
        if not (Empleado.MIN_DIGITOS_TELEFONO <= digitos <= Empleado.MAX_DIGITOS_TELEFONO):
            raise ValueError(
                f"El teléfono debe tener entre {Empleado.MIN_DIGITOS_TELEFONO} "
                f"y {Empleado.MAX_DIGITOS_TELEFONO} dígitos.")
        return telefono

    @staticmethod
    def validar_fecha(fecha):
        """Acepta un date o un texto 'AAAA-MM-DD'. Devuelve siempre un date."""
        if isinstance(fecha, datetime):
            return fecha.date()
        if isinstance(fecha, date):
            return fecha
        if not isinstance(fecha, str):
            raise ValueError("La fecha debe tener el formato AAAA-MM-DD.")
        try:
            return datetime.strptime(fecha.strip()[:10], "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("La fecha debe tener el formato AAAA-MM-DD.") from None

    @staticmethod
    def validar_salario(salario):
        if isinstance(salario, bool):
            raise ValueError("El salario debe ser un número.")
        try:
            valor = float(salario)
        except (TypeError, ValueError):
            raise ValueError("El salario debe ser un número.") from None
        if valor != valor or valor in (float("inf"), float("-inf")):
            raise ValueError("El salario debe ser un número.")
        if valor < 0:
            raise ValueError("El salario no puede ser negativo")
        return valor

    # ---------- propiedades (encapsulamiento: cada setter valida) ----------
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        self._correo = self.validar_correo(valor)

    @property
    def direccion(self):
        return self._direccion

    @direccion.setter
    def direccion(self, valor):
        self._direccion = self.validar_direccion(valor)

    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        self._telefono = self.validar_telefono(valor)

    @property
    def fecha_inicio_contrato(self):
        return self._fecha_inicio_contrato

    @fecha_inicio_contrato.setter
    def fecha_inicio_contrato(self, valor):
        self._fecha_inicio_contrato = self.validar_fecha(valor)

    @property
    def salario(self):
        return self._salario

    @salario.setter
    def salario(self, valor):
        self._salario = self.validar_salario(valor)

    # Paso 5 · validar la referencia con una propiedad
    @property
    def departamento(self):
        return self._departamento

    @departamento.setter
    def departamento(self, valor):
        from departamento import Departamento   # import local: evita import circular
        if valor is not None and not isinstance(valor, Departamento):
            raise ValueError("Asigna un Departamento o None.")
        self._departamento = valor

    # Relación Empleado 0..* — 0..* Proyecto (la coordina Proyecto.agregar_empleado)
    @property
    def proyectos(self):
        return list(self._proyectos)          # copia: no se modifica desde afuera

    def _registrar_proyecto(self, proyecto):
        if proyecto not in self._proyectos:
            self._proyectos.append(proyecto)

    def _quitar_proyecto(self, proyecto):
        if proyecto in self._proyectos:
            self._proyectos.remove(proyecto)

    # Registro de tiempo de trabajo
    @property
    def registros(self):
        return list(self._registros)          # copia: no se modifica desde afuera

    def registrar_horas(self, fecha, horas, descripcion, proyecto):
        from dominio.registro_tiempo import RegistroTiempo   # import local: evita ciclo
        registro = RegistroTiempo(fecha, horas, descripcion, proyecto)
        self._registros.append(registro)
        return registro

    def obtener_datos(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "direccion": self.direccion,
            "telefono": self.telefono,
            "correo": self.correo,
            "fecha_inicio_contrato": self.fecha_inicio_contrato.isoformat(),
            "salario": self.salario,
        }
