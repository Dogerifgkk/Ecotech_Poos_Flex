# persistencia/registro_tiempo_dao.py
from persistencia.conexion import marcador, transaccion
from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo
from empleado import Empleado

_COLUMNAS = """r.id, r.fecha, r.horas, r.descripcion, r.estado, r.motivo_rechazo,
               r.revisado_por, r.fecha_revision, r.empleado_id,
               p.id, p.nombre, p.estado"""
_DESDE = "FROM registro_tiempo r JOIN proyecto p ON p.id = r.proyecto_id"


def _fecha(valor):
    return None if valor is None else Empleado.validar_fecha(valor)


def _reconstruir(fila):
    (id_r, fecha, horas, descripcion, estado, motivo, revisado_por, fecha_revision,
     id_empleado, id_p, nombre_p, estado_p) = fila
    return RegistroTiempo(
        _fecha(fecha), horas, descripcion or "",
        Proyecto(nombre_p, id=id_p, estado=estado_p),
        id=id_r, estado=estado, motivo_rechazo=motivo or "",
        id_empleado=id_empleado, revisado_por=revisado_por,
        fecha_revision=_fecha(fecha_revision))


class RegistroTiempoDAO:
    @staticmethod
    def insertar(registro: RegistroTiempo, id_empleado):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                "INSERT INTO registro_tiempo (empleado_id, proyecto_id, fecha, horas, "
                f"descripcion, estado, motivo_rechazo) VALUES ({m}, {m}, {m}, {m}, {m}, {m}, {m})",
                (id_empleado, registro.proyecto.id, registro.fecha.isoformat(),
                 registro.horas, registro.descripcion, registro.estado,
                 registro.motivo_rechazo),
            )
            registro.id = cursor.lastrowid
        registro.id_empleado = id_empleado
        return registro

    @staticmethod
    def listar_por_empleado(id_empleado):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"SELECT {_COLUMNAS} {_DESDE} WHERE r.empleado_id = {m} ORDER BY r.fecha, r.id",
                (id_empleado,),
            )
            filas = cursor.fetchall()
        return [_reconstruir(fila) for fila in filas]

    @staticmethod
    def buscar_por_id(id_registro):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(f"SELECT {_COLUMNAS} {_DESDE} WHERE r.id = {m}", (id_registro,))
            fila = cursor.fetchone()
        return None if fila is None else _reconstruir(fila)

    @staticmethod
    def listar_pendientes():
        """Pendientes de proyectos activos: (id, empleado, proyecto, fecha, horas, descripción)."""
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""SELECT r.id, e.nombre, p.nombre, r.fecha, r.horas, r.descripcion
                    FROM registro_tiempo r
                    JOIN empleado e ON e.id = r.empleado_id
                    JOIN proyecto p ON p.id = r.proyecto_id
                    WHERE r.estado = {m} AND p.estado = {m}
                    ORDER BY r.fecha, r.id""",
                (RegistroTiempo.PENDIENTE, Proyecto.ACTIVO),
            )
            filas = cursor.fetchall()
        return [(i, nombre_e, nombre_p, str(fecha), float(horas), descripcion or "")
                for i, nombre_e, nombre_p, fecha, horas, descripcion in filas]

    @staticmethod
    def contar_pendientes(id_proyecto):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"SELECT COUNT(*) FROM registro_tiempo WHERE proyecto_id = {m} AND estado = {m}",
                (id_proyecto, RegistroTiempo.PENDIENTE),
            )
            return int(cursor.fetchone()[0])

    @staticmethod
    def total_aprobadas(id_empleado):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                "SELECT COALESCE(SUM(horas), 0) FROM registro_tiempo "
                f"WHERE empleado_id = {m} AND estado = {m}",
                (id_empleado, RegistroTiempo.APROBADO),
            )
            return float(cursor.fetchone()[0])

    @staticmethod
    def resumen_aprobado_por_empleado(id_proyecto):
        """[(nombre del empleado asignado, horas aprobadas)]; sin aprobadas suma 0."""
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""SELECT e.nombre, COALESCE(SUM(r.horas), 0)
                    FROM empleado_proyecto ep
                    JOIN empleado e ON e.id = ep.empleado_id
                    LEFT JOIN registro_tiempo r
                           ON r.empleado_id = ep.empleado_id
                          AND r.proyecto_id = ep.proyecto_id
                          AND r.estado = {m}
                    WHERE ep.proyecto_id = {m}
                    GROUP BY e.id, e.nombre
                    ORDER BY e.nombre""",
                (RegistroTiempo.APROBADO, id_proyecto),
            )
            filas = cursor.fetchall()
        return [(nombre, float(total)) for nombre, total in filas]

    @staticmethod
    def actualizar_revision(registro: RegistroTiempo, estado_previo):
        """Aprueba o rechaza solo si el registro sigue en estado_previo y su proyecto está activo."""
        m = marcador()
        fecha_revision = registro.fecha_revision.isoformat() if registro.fecha_revision else None
        with transaccion() as cursor:
            cursor.execute(
                f"""UPDATE registro_tiempo
                    SET estado = {m}, motivo_rechazo = {m}, revisado_por = {m},
                        fecha_revision = {m}
                    WHERE id = {m} AND estado = {m}
                      AND proyecto_id IN (SELECT id FROM proyecto WHERE estado = {m})""",
                (registro.estado, registro.motivo_rechazo, registro.revisado_por,
                 fecha_revision, registro.id, estado_previo, Proyecto.ACTIVO),
            )
            return cursor.rowcount == 1

    @staticmethod
    def actualizar_correccion(registro: RegistroTiempo, id_empleado):
        """Guarda la corrección solo si es del empleado, está rechazada y su proyecto sigue activo."""
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""UPDATE registro_tiempo
                    SET fecha = {m}, horas = {m}, descripcion = {m}, estado = {m},
                        motivo_rechazo = {m}, revisado_por = NULL, fecha_revision = NULL
                    WHERE id = {m} AND empleado_id = {m} AND estado = {m}
                      AND proyecto_id IN (SELECT id FROM proyecto WHERE estado = {m})""",
                (registro.fecha.isoformat(), registro.horas, registro.descripcion,
                 registro.estado, registro.motivo_rechazo, registro.id, id_empleado,
                 RegistroTiempo.RECHAZADO, Proyecto.ACTIVO),
            )
            return cursor.rowcount == 1
