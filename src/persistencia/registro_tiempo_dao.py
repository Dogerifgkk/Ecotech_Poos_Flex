# persistencia/registro_tiempo_dao.py
from persistencia.conexion import marcador, transaccion
from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo


class RegistroTiempoDAO:
    @staticmethod
    def insertar(registro: RegistroTiempo, id_empleado):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                "INSERT INTO registro_tiempo (empleado_id, proyecto_id, fecha, horas, descripcion) "
                f"VALUES ({m}, {m}, {m}, {m}, {m})",
                (id_empleado, registro.proyecto.id, registro.fecha.isoformat(),
                 registro.horas, registro.descripcion),
            )
            registro.id = cursor.lastrowid
        return registro

    @staticmethod
    def listar_por_empleado(id_empleado):
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""SELECT r.id, r.fecha, r.horas, r.descripcion, p.id, p.nombre
                    FROM registro_tiempo r
                    JOIN proyecto p ON p.id = r.proyecto_id
                    WHERE r.empleado_id = {m}
                    ORDER BY r.fecha, r.id""",
                (id_empleado,),
            )
            filas = cursor.fetchall()
        return [RegistroTiempo(fecha, horas, descripcion or "",
                               Proyecto(nombre_p, id=id_p), id=id_r)
                for id_r, fecha, horas, descripcion, id_p, nombre_p in filas]

    @staticmethod
    def total_horas(id_empleado, id_proyecto=None):
        m = marcador()
        sql = f"SELECT COALESCE(SUM(horas), 0) FROM registro_tiempo WHERE empleado_id = {m}"
        parametros = [id_empleado]
        if id_proyecto is not None:
            sql += f" AND proyecto_id = {m}"
            parametros.append(id_proyecto)
        with transaccion() as cursor:
            cursor.execute(sql, tuple(parametros))
            return float(cursor.fetchone()[0])

    @staticmethod
    def horas_por_empleado(id_proyecto):
        """[(nombre del empleado, total de horas)] de un proyecto."""
        m = marcador()
        with transaccion() as cursor:
            cursor.execute(
                f"""SELECT e.nombre, SUM(r.horas)
                    FROM registro_tiempo r
                    JOIN empleado e ON e.id = r.empleado_id
                    WHERE r.proyecto_id = {m}
                    GROUP BY e.id, e.nombre
                    ORDER BY e.nombre""",
                (id_proyecto,),
            )
            filas = cursor.fetchall()
        return [(nombre, float(total)) for nombre, total in filas]
