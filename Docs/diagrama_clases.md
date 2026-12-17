# Diagrama de clases · EcoTech (Unidad 4)

Refleja lo implementado en `src/`. La versión editable y con conectores está en
`Docs/diagramas/5_clases_uml.drawio` (imagen: `5_clases_uml.png`).

```mermaid
classDiagram
    class Usuario {
        -int id
        -int empleado_id
        -str nombre_usuario
        -str password_hash
        -str rol
        +normalizar_usuario(nombre)$
        +validar_clave(clave)$
    }
    class Empleado {
        -int id
        -str _nombre
        -str _correo
        -str _direccion
        -str _telefono
        -date _fecha_inicio_contrato
        -float _salario
        -Departamento _departamento
        +registrar_horas(fecha, horas, descripcion, proyecto)
        +obtener_datos() dict
        +proyectos list
        +registros list
    }
    class Departamento {
        -int id
        -str _nombre
        -str descripcion
        -gerente
        -list _empleados
        +agregar_empleado(empleado)
        +quitar_empleado(empleado)
        +obtener_datos() dict
    }
    class Proyecto {
        -int id
        -str _nombre
        -str _descripcion
        -date _fecha_inicio
        -str _estado  "activo | cerrado"
        -list _empleados
        +esta_cerrado bool
        +agregar_empleado(empleado)
        +quitar_empleado(empleado)
        +obtener_datos() dict
    }
    class RegistroTiempo {
        -int id
        -int id_empleado
        -date _fecha
        -float _horas
        -str _descripcion
        -Proyecto _proyecto
        -str _estado  "pendiente | aprobado | rechazado"
        +str motivo_rechazo
        +int revisado_por
        +date fecha_revision
        +aprobar(revisor_id, fecha)
        +rechazar(motivo, revisor_id, fecha)
        +corregir(fecha, horas, descripcion)
        +validar_horas(horas)$
        +validar_motivo(motivo)$
    }
    class Indicador {
        -str codigo
        -str fecha
        -float valor
    }
    class ReporteEmpleados {
        +list empleados
        +generar() str
    }
    class ReportePorDepartamento {
        +Departamento departamento
        +generar() str
    }

    Usuario "0..1" -- "1" Empleado : empleado_id
    Empleado "0..*" -- "0..1" Departamento : pertenece
    Empleado "0..*" -- "0..*" Proyecto : asignado
    Empleado "1" -- "0..*" RegistroTiempo : registra
    Proyecto "1" -- "0..*" RegistroTiempo : contiene
    ReporteEmpleados <|-- ReportePorDepartamento
```

## Cambios de la Unidad 4

| Clase | Cambio | Regla del negocio que sostiene |
|---|---|---|
| `RegistroTiempo` | `estado`, `motivo_rechazo`, `revisado_por`, `fecha_revision`; métodos `aprobar`, `rechazar`, `corregir` | Registro nuevo pendiente; rechazo con motivo; corrección vuelve a pendiente; se conserva la decisión, el responsable y la fecha |
| `Proyecto` | `estado` (activo/cerrado) y `esta_cerrado` | Cierre bloquea altas, correcciones, revisiones, cambios de equipo y borrado |

Las transiciones de estado viven en el dominio (`RegistroTiempo`) y el servicio las confirma en la BD con un
`UPDATE ... WHERE estado = <estado previo>`, de modo que dos operaciones simultáneas no pisan la decisión.
