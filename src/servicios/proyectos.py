# servicios/proyectos.py
# Menú -> servicio (permiso + reglas) -> DAO (SQL)
from dominio.proyecto import Proyecto
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import exigir_admin


def crear_proyecto(usuario, nombre, descripcion="", fecha_inicio=None):
    exigir_admin(usuario)
    return ProyectoDAO.insertar(Proyecto(nombre, descripcion, fecha_inicio))


def listar_proyectos(usuario):
    exigir_admin(usuario)
    return ProyectoDAO.listar()


def consultar_proyecto(usuario, id_proyecto):
    """Devuelve el proyecto con sus empleados, o None si no existe."""
    exigir_admin(usuario)
    return ProyectoDAO.buscar_con_empleados(id_proyecto)


def eliminar_proyecto(usuario, id_proyecto):
    """Lanza ErrorIntegridad si el proyecto aún tiene empleados asignados."""
    exigir_admin(usuario)
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is not None and proyecto.esta_cerrado:
        raise ValueError("El proyecto está cerrado: conserva sus datos y no se elimina.")
    return ProyectoDAO.eliminar(id_proyecto)


def cerrar_proyecto(usuario, id_proyecto):
    """Solo admin. Rechaza el cierre si quedan registros pendientes."""
    exigir_admin(usuario)
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        raise ValueError("No existe un proyecto con ese ID.")
    if proyecto.esta_cerrado:
        raise ValueError("El proyecto ya está cerrado.")
    pendientes = RegistroTiempoDAO.contar_pendientes(id_proyecto)
    if pendientes:
        raise ValueError(f"No se puede cerrar: quedan {pendientes} registro(s) pendiente(s).")
    if not ProyectoDAO.cerrar(id_proyecto):
        raise ValueError("No se cerró: el proyecto cambió o tiene registros pendientes.")
    proyecto.estado = Proyecto.CERRADO
    return proyecto


def _cargar(id_empleado, id_proyecto):
    empleado = EmpleadoDAO.buscar_por_id(id_empleado)
    if empleado is None:
        raise ValueError("No existe un empleado con ese ID.")
    proyecto = ProyectoDAO.buscar_con_empleados(id_proyecto)
    if proyecto is None:
        raise ValueError("No existe un proyecto con ese ID.")
    return empleado, proyecto


def asignar_empleado(usuario, id_empleado, id_proyecto):
    """True si se asignó; False si ya estaba asignado (no se duplica)."""
    exigir_admin(usuario)
    empleado, proyecto = _cargar(id_empleado, id_proyecto)
    if proyecto.esta_cerrado:
        raise ValueError("El proyecto está cerrado: no admite cambios en su equipo.")
    if any(e.id == empleado.id for e in proyecto.empleados):
        return False
    proyecto.agregar_empleado(empleado)            # el dominio relaciona los objetos
    ProyectoDAO.asignar(empleado.id, proyecto.id)  # el DAO guarda la relación
    return True


def quitar_empleado(usuario, id_empleado, id_proyecto):
    """True si se quitó; False si no estaba asignado."""
    exigir_admin(usuario)
    empleado, proyecto = _cargar(id_empleado, id_proyecto)
    if proyecto.esta_cerrado:
        raise ValueError("El proyecto está cerrado: no admite cambios en su equipo.")
    asignado = next((e for e in proyecto.empleados if e.id == empleado.id), None)
    if asignado is None:
        return False
    proyecto.quitar_empleado(asignado)
    return ProyectoDAO.desasignar(empleado.id, proyecto.id) == 1
