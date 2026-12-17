# servicios/tiempo.py
# Menú -> servicio (permiso + reglas) -> DAO (SQL)
from datetime import date

from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import campo, exigir_admin, exigir_sesion


def _registro_propio(usuario, id_registro):
    exigir_sesion(usuario)
    registro = RegistroTiempoDAO.buscar_por_id(id_registro)
    if registro is None or registro.id_empleado != campo(usuario, "empleado_id"):
        raise ValueError("No existe un registro tuyo con ese ID.")
    return registro


def _registro_revisable(id_registro):
    registro = RegistroTiempoDAO.buscar_por_id(id_registro)
    if registro is None:
        raise ValueError("No existe un registro con ese ID.")
    if registro.proyecto.esta_cerrado:
        raise ValueError("El proyecto está cerrado; sus registros ya no se revisan.")
    return registro


def mis_proyectos(usuario):
    """Proyectos a los que está asignado el empleado de la sesión."""
    exigir_sesion(usuario)
    return ProyectoDAO.proyectos_de_empleado(campo(usuario, "empleado_id"))


def registrar_horas(usuario, id_proyecto, fecha, horas, descripcion=""):
    """Registra horas propias como pendientes. El empleado sale de la sesión, no se escribe a mano."""
    exigir_sesion(usuario)
    empleado = EmpleadoDAO.buscar_por_id(campo(usuario, "empleado_id"))
    if empleado is None:
        raise ValueError("No se encontró tu ficha de empleado.")
    proyecto = ProyectoDAO.buscar_con_empleados(id_proyecto)
    if proyecto is None:
        raise ValueError("No existe un proyecto con ese ID.")
    if not any(e.id == empleado.id for e in proyecto.empleados):
        raise ValueError("No estás asignado a ese proyecto.")
    if proyecto.esta_cerrado:
        raise ValueError("El proyecto está cerrado y no admite registros nuevos.")
    registro = empleado.registrar_horas(fecha, horas, descripcion, proyecto)   # valida
    return RegistroTiempoDAO.insertar(registro, empleado.id)


def mis_horas(usuario):
    """Devuelve (registros con su estado y motivo, total de horas aprobadas)."""
    exigir_sesion(usuario)
    id_empleado = campo(usuario, "empleado_id")
    return (RegistroTiempoDAO.listar_por_empleado(id_empleado),
            RegistroTiempoDAO.total_aprobadas(id_empleado))


def corregir_rechazado(usuario, id_registro, fecha, horas, descripcion=""):
    """El dueño corrige un registro rechazado y lo reenvía (vuelve a pendiente)."""
    registro = _registro_propio(usuario, id_registro)
    if registro.proyecto.esta_cerrado:
        raise ValueError("El proyecto está cerrado; el registro no puede corregirse.")
    registro.corregir(fecha, horas, descripcion)             # valida estado y datos
    if not RegistroTiempoDAO.actualizar_correccion(registro, registro.id_empleado):
        raise ValueError("El registro ya no está rechazado o su proyecto se cerró. Consulta de nuevo.")
    return registro


def listar_pendientes(usuario):
    """Solo admin. Registros pendientes de proyectos activos."""
    exigir_admin(usuario)
    return RegistroTiempoDAO.listar_pendientes()


def aprobar_registro(usuario, id_registro):
    exigir_admin(usuario)
    registro = _registro_revisable(id_registro)
    estado_previo = registro.estado
    registro.aprobar(campo(usuario, "empleado_id"), date.today())   # valida que sea pendiente
    if not RegistroTiempoDAO.actualizar_revision(registro, estado_previo):
        raise ValueError("El registro ya fue revisado o su proyecto se cerró. Consulta de nuevo.")
    return registro


def rechazar_registro(usuario, id_registro, motivo):
    exigir_admin(usuario)
    registro = _registro_revisable(id_registro)
    estado_previo = registro.estado
    registro.rechazar(motivo, campo(usuario, "empleado_id"), date.today())   # exige motivo
    if not RegistroTiempoDAO.actualizar_revision(registro, estado_previo):
        raise ValueError("El registro ya fue revisado o su proyecto se cerró. Consulta de nuevo.")
    return registro


def resumen_proyecto(usuario, id_proyecto):
    """Solo admin. Devuelve (proyecto, [(empleado, horas aprobadas)]) o (None, [])."""
    exigir_admin(usuario)
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        return None, []
    return proyecto, RegistroTiempoDAO.resumen_aprobado_por_empleado(id_proyecto)
