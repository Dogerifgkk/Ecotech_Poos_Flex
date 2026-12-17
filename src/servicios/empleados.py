# servicios/empleados.py
# Capa de servicio: comprueba el permiso y luego llama al DAO.
# Trayecto de cada acción:  menú -> servicio (permiso + reglas) -> DAO (SQL)
from departamento import Departamento
from empleado import Empleado
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO
from servicios.permisos import campo, exigir_admin, exigir_sesion


def registrar_empleado(usuario, nombre, correo, direccion="", telefono="",
                       fecha_inicio_contrato=None, salario=0.0):
    exigir_admin(usuario)
    empleado = Empleado(nombre=nombre, correo=correo, direccion=direccion,
                        telefono=telefono, fecha_inicio_contrato=fecha_inicio_contrato,
                        salario=salario)                   # valida (ValueError)
    if EmpleadoDAO.buscar_por_correo(empleado.correo) is not None:
        raise ValueError("Ya existe un empleado con ese correo.")
    return EmpleadoDAO.insertar(empleado)


def listar_empleados(usuario):
    exigir_admin(usuario)
    return EmpleadoDAO.listar()


def buscar_empleado(usuario, id_empleado):
    exigir_admin(usuario)
    return EmpleadoDAO.buscar_por_id(id_empleado)


CAMPOS_EDITABLES = ("nombre", "correo", "direccion", "telefono",
                    "fecha_inicio_contrato", "salario")


def actualizar_empleado(usuario, empleado, **cambios):
    """Cambia uno o más atributos. Cada setter de Empleado valida el valor nuevo;
    si alguno falla, se restauran los valores anteriores y nada se guarda."""
    exigir_admin(usuario)
    desconocidos = set(cambios) - set(CAMPOS_EDITABLES)
    if desconocidos:
        raise ValueError("Campo no editable: " + ", ".join(sorted(desconocidos)))
    if "correo" in cambios:
        nuevo = Empleado.validar_correo(cambios["correo"])
        otro = EmpleadoDAO.buscar_por_correo(nuevo)
        if otro is not None and otro.id != empleado.id:
            raise ValueError("Ya existe un empleado con ese correo.")
    anteriores = {campo: getattr(empleado, campo) for campo in cambios}
    try:
        for campo, valor in cambios.items():
            setattr(empleado, campo, valor)       # pasa por el setter: valida
    except ValueError:
        for campo, valor in anteriores.items():
            setattr(empleado, campo, valor)
        raise
    return EmpleadoDAO.actualizar(empleado)


def actualizar_correo(usuario, empleado, nuevo_correo):
    return actualizar_empleado(usuario, empleado, correo=nuevo_correo)


def eliminar_empleado(usuario, id_empleado):
    exigir_admin(usuario)
    return EmpleadoDAO.eliminar(id_empleado)


def crear_departamento(usuario, nombre, descripcion=""):
    exigir_admin(usuario)
    return DepartamentoDAO.insertar(Departamento(nombre, descripcion))


def listar_departamentos(usuario):
    exigir_admin(usuario)
    return DepartamentoDAO.listar()


def buscar_departamento(usuario, id_departamento):
    exigir_admin(usuario)
    return DepartamentoDAO.buscar_por_id(id_departamento)


def eliminar_departamento(usuario, id_departamento):
    """Lanza ErrorIntegridad si el departamento todavía tiene empleados."""
    exigir_admin(usuario)
    return DepartamentoDAO.eliminar(id_departamento)


def asignar_departamento(usuario, empleado, departamento):
    """El dominio relaciona los objetos; el DAO guarda la clave foránea."""
    exigir_admin(usuario)
    departamento.agregar_empleado(empleado)
    return EmpleadoDAO.actualizar_departamento(empleado)


def consultar_departamento(usuario, id_departamento):
    exigir_admin(usuario)
    return DepartamentoDAO.buscar_con_empleados(id_departamento)


def datos_para_reportes(usuario, id_departamento):
    """Devuelve (lista general de empleados, departamento completo o None)."""
    exigir_admin(usuario)
    departamento = DepartamentoDAO.buscar_con_empleados(id_departamento)
    if departamento is None:
        return None, None
    return EmpleadoDAO.listar(), departamento


def consultar_mi_ficha(usuario):
    """El ID sale de la sesión: nadie puede pedir la ficha de otra persona aquí."""
    exigir_sesion(usuario)
    return EmpleadoDAO.buscar_por_id(campo(usuario, "empleado_id"))
