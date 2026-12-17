# persistencia/proyecto_dao.py
from persistencia.conexion import marcador, transaccion
from dominio.proyecto import Proyecto
from empleado import Empleado


def reconstruir_proyecto(filas):
    """filas: (proy_id, proy_nombre, proy_desc, proy_fecha, emp_id, emp_nombre, emp_correo)."""
    if not filas:
        return None
    primera = filas[0]
    proyecto = Proyecto(primera[1], primera[2] or "", primera[3], id=primera[0])
    for _, _, _, _, id_emp, nombre, correo in filas:
        if id_emp is not None:
            proyecto.agregar_empleado(Empleado(nombre, correo, id=id_emp))
    return proyecto


class ProyectoDAO:
    @staticmethod
    def insertar(proyecto: Proyecto):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"INSERT INTO proyecto (nombre, descripcion, fecha_inicio) "
                f"VALUES ({m}, {m}, {m})",
                (proyecto.nombre, proyecto.descripcion, proyecto.fecha_inicio.isoformat()),
            )
            proyecto.id = cursor.lastrowid
        return proyecto

    @staticmethod
    def listar():
        with transaccion() as cursor:
            cursor.execute(
                "SELECT id, nombre, descripcion, fecha_inicio FROM proyecto ORDER BY id")
            filas = cursor.fetchall()
        return [Proyecto(n, d or "", f, id=i) for i, n, d, f in filas]

    @staticmethod
    def buscar_por_id(id_proyecto):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                "SELECT id, nombre, descripcion, fecha_inicio FROM proyecto "
                f"WHERE id = {m}", (id_proyecto,))
            fila = cursor.fetchone()
        return None if fila is None else Proyecto(fila[1], fila[2] or "", fila[3], id=fila[0])

    @staticmethod
    def buscar_con_empleados(id_proyecto):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""SELECT p.id, p.nombre, p.descripcion, p.fecha_inicio,
                           e.id AS id_e, e.nombre AS nombre_e, e.correo
                    FROM proyecto p
                    LEFT JOIN empleado_proyecto ep ON ep.proyecto_id = p.id
                    LEFT JOIN empleado e ON e.id = ep.empleado_id
                    WHERE p.id = {m}
                    ORDER BY e.id""",
                (id_proyecto,),
            )
            filas = cursor.fetchall()
        return reconstruir_proyecto(filas)

    @staticmethod
    def eliminar(id_proyecto):
        """Lanza ErrorIntegridad si el proyecto aún tiene empleados asignados."""
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(f"DELETE FROM proyecto WHERE id = {m}", (id_proyecto,))
            return cursor.rowcount

    @staticmethod
    def asignar(id_empleado, id_proyecto):
        """Guarda la relación. Lanza ErrorIntegridad si ya existe o si algún ID no existe."""
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"INSERT INTO empleado_proyecto (empleado_id, proyecto_id) VALUES ({m}, {m})",
                (id_empleado, id_proyecto),
            )

    @staticmethod
    def desasignar(id_empleado, id_proyecto):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"DELETE FROM empleado_proyecto WHERE empleado_id = {m} AND proyecto_id = {m}",
                (id_empleado, id_proyecto),
            )
            return cursor.rowcount

    @staticmethod
    def proyectos_de_empleado(id_empleado):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""SELECT p.id, p.nombre, p.descripcion, p.fecha_inicio
                    FROM proyecto p
                    JOIN empleado_proyecto ep ON ep.proyecto_id = p.id
                    WHERE ep.empleado_id = {m}
                    ORDER BY p.id""",
                (id_empleado,),
            )
            filas = cursor.fetchall()
        return [Proyecto(n, d or "", f, id=i) for i, n, d, f in filas]
