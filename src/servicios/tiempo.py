# servicios/tiempo.py
# Menú -> servicio (permiso + reglas) -> DAO (SQL)
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import campo, exigir_admin, exigir_sesion


def mis_proyectos(usuario):
    """Proyectos a los que está asignado el empleado de la sesión."""
    exigir_sesion(usuario)
    return ProyectoDAO.proyectos_de_empleado(campo(usuario, "empleado_id"))


def registrar_horas(usuario, id_proyecto, fecha, horas, descripcion=""):
    """Registra horas propias. El empleado sale de la sesión, no se escribe a mano."""
    exigir_sesion(usuario)
    empleado = EmpleadoDAO.buscar_por_id(campo(usuario, "empleado_id"))
    if empleado is None:
        raise ValueError("No se encontró tu ficha de empleado.")
    proyecto = ProyectoDAO.buscar_con_empleados(id_proyecto)
    if proyecto is None:
        raise ValueError("No existe un proyecto con ese ID.")
    if not any(e.id == empleado.id for e in proyecto.empleados):
        raise ValueError("No estás asignado a ese proyecto.")
    registro = empleado.registrar_horas(fecha, horas, descripcion, proyecto)   # valida
    return RegistroTiempoDAO.insertar(registro, empleado.id)


def mis_horas(usuario):
    """Devuelve (lista de registros, total de horas) del empleado de la sesión."""
    exigir_sesion(usuario)
    id_empleado = campo(usuario, "empleado_id")
    return (RegistroTiempoDAO.listar_por_empleado(id_empleado),
            RegistroTiempoDAO.total_horas(id_empleado))


def horas_de_proyecto(usuario, id_proyecto):
    """Solo admin. Devuelve (proyecto, [(empleado, horas)]) o (None, [])."""
    exigir_admin(usuario)
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        return None, []
    return proyecto, RegistroTiempoDAO.horas_por_empleado(id_proyecto)
