# Guía de Jira · EcoTech Unidad 4 (paso a paso)

Trabajo individual: tú eres el único integrante. El backlog completo está en `backlog_ecotech_u4.csv` (97 filas: 6 épicas, 19 RF/RNF, 14 historias, subtareas y tareas de documentación). Hay dos caminos: importarlo (rápido) o crearlo a mano con las tablas de abajo.

## 1. Crear el proyecto
1. Jira → **Proyectos → Crear proyecto → Scrum**. Tipo "gestionado por la empresa" o "por el equipo" da igual.
2. Nombre: `EcoTech U4`, clave: `ECO`. Anota la URL del tablero: va en la portada de la ficha técnica.
3. Tu cuenta es la única en el proyecto. Si tu docente pide verlo, **Configuración del proyecto → Personas → Agregar personas** con su correo.

## 2. Importar el backlog (camino rápido)
1. **Configuración (engranaje) → Sistema → Importación externa → CSV** (en algunos Jira: ··· del backlog → *Importar incidencias*).
2. Sube `backlog_ecotech_u4.csv`; elige el proyecto ECO.
3. Mapeo de campos: Summary→Resumen, Issue Type→Tipo, Description→Descripción, Priority→Prioridad (los valores `Alta/Media` se asignan a *High/Medium*; si no existen, mapéalos en el paso de valores), Story Points→Story point estimate, Labels→Etiquetas, Parent→**Parent** (o *Epic Link* para historias y *Parent* para subtareas), Status→Estado (si falla, deja "No mapear" y mueve los estados a mano), Sprint→Sprint.
4. **Issue Id** sirve para enlazar padre-hijo: márcalo como "ID de incidencia" y `Parent` como "ID del padre".
5. Revisa que veas 6 épicas, 14 historias y que cada historia tenga sus subtareas. Si el importador no enlaza los padres, usa el camino manual (sección 3) solo para esa parte.

## 3. Crear a mano (si la importación falla)
Orden: épicas → RF/RNF → historias → subtareas → tareas de documentación.

### Épicas

| Id | Nombre | Descripción |
|---|---|---|
| EP-1 | Análisis y requerimientos | Levantar procesos, RF/RNF con prioridad y criterios de aceptación. |
| EP-2 | Modelado y diagramas | 3 BPMN, casos de uso integrado, clases UML y modelo físico de BD. |
| EP-3 | Revisión y corrección de horas | Proceso existente (registro) y nuevo (revisar/corregir). |
| EP-4 | Cierre de proyecto y resumen | Proceso nuevo: cierre, bloqueo y resumen de horas aprobadas. |
| EP-5 | Seguridad, persistencia y pruebas | Permisos, bcrypt, SQL parametrizado, SQLite y MySQL, pruebas. |
| EP-6 | Documentación y entrega | README, ramas y PR, ficha técnica, uso de IA, defensa. |

### Requerimientos funcionales (tarea en EP-1, etiqueta RF)

| Id | Requerimiento | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-01 | Registrar horas en proyecto asignado y activo; nace pendiente | Alta | Horas en (0,24]; fecha y descripción válidas; estado inicial pendiente |
| RF-02 | El empleado consulta sus registros con estado y motivo | Media | Solo ve los suyos |
| RF-03 | El administrador lista registros pendientes | Alta | Solo administrador; solo pendientes |
| RF-04 | El administrador aprueba un registro pendiente | Alta | Guarda revisor y fecha; no se puede revisar dos veces |
| RF-05 | El administrador rechaza con motivo obligatorio | Alta | Sin motivo no se rechaza; máximo 255 caracteres |
| RF-06 | El empleado corrige y reenvía un registro propio rechazado | Alta | Vuelve a pendiente; ajenos y no rechazados se bloquean |
| RF-07 | Un registro aprobado no se puede modificar | Alta | Corregir, aprobar o rechazar fallan sin cambios |
| RF-08 | El administrador cierra un proyecto sin pendientes | Alta | Con pendientes se rechaza informando cuántos |
| RF-09 | Un proyecto cerrado bloquea altas, correcciones, revisiones, cambios de equipo y borrado | Alta | 5 bloqueos verificados |
| RF-10 | Resumen de horas aprobadas por empleado y total | Alta | Solo aprobadas; solo administrador |
| RF-11 | Consultas disponibles tras el cierre | Media | Resumen y listados siguen funcionando |
| RF-12 | Persistir estados, motivo, revisor y fecha en SQLite y MySQL | Alta | Datos intactos tras reiniciar |

### Requerimientos no funcionales (tarea en EP-1, etiqueta RNF)

| Id | Requerimiento | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RNF-01 | Contraseñas con hash bcrypt; nunca en texto plano | Alta | La BD guarda hash; repr no lo muestra |
| RNF-02 | Todo SQL parametrizado | Alta | Sin concatenación en DAOs |
| RNF-03 | Permisos validados en servicios, no solo en menú | Alta | Pruebas de acceso por rol |
| RNF-04 | Secretos fuera del repositorio | Alta | .env ignorado; .env.example incluido |
| RNF-05 | Mensajes de error sin detalles internos | Media | Detalle solo en ecotech.log |
| RNF-06 | Arquitectura en capas (dominio, persistencia, servicios, presentación) | Media | Dominio sin SQL ni input() |
| RNF-07 | Portabilidad SQLite/MySQL y seguridad ante concurrencia | Alta | Marcador ?/%s; UPDATE condicional por estado |

### Historias de usuario, escenarios y subtareas

En cada historia, pega el texto completo (historia + escenarios) en **Descripción**. Cada línea de tareas es una **subtarea**.

#### HU-01 · Registrar horas en un proyecto asignado
- Épica: EP-3 · Prioridad: Alta · Puntos: 3 · Hito: Clase 1

```
Como empleado quiero registrar horas trabajadas para que queden pendientes de revisión.
Escenario 1 (éxito): Dado un empleado asignado a un proyecto activo, Cuando registra fecha, 8 horas y descripción, Entonces el registro se guarda con estado 'pendiente'.
Escenario 2 (horas inválidas): Dado un empleado asignado, Cuando ingresa 0, 25 o texto como horas, Entonces el sistema rechaza con mensaje y no guarda nada.
Escenario 3 (no asignado): Dado un proyecto al que no pertenece, Cuando intenta registrar, Entonces se rechaza.
Escenario 4 (proyecto cerrado): Dado un proyecto cerrado, Cuando intenta registrar, Entonces se rechaza.
```
Subtareas:
- Validar horas (0<h<=24), fecha y descripción en RegistroTiempo
- Servicio registrar_horas con comprobación de asignación y proyecto activo
- Menú de empleado: registrar horas
- Pruebas: éxito, horas inválidas, no asignado, proyecto cerrado

#### HU-02 · Consultar mis horas con estado y motivo
- Épica: EP-3 · Prioridad: Media · Puntos: 2 · Hito: Clase 2

```
Como empleado quiero ver mis registros con su estado para saber si fueron aprobados o rechazados.
Escenario 1: Dado un empleado con registros, Cuando consulta, Entonces ve fecha, horas, estado y motivo de rechazo si existe.
Escenario 2 (propiedad): Dado otro empleado, Cuando consulta, Entonces solo ve los suyos.
```
Subtareas:
- Consulta por empleado en RegistroTiempoDAO
- Opción de menú con estado y motivo
- Prueba de visibilidad por propietario

#### HU-03 · Listar registros pendientes (administrador)
- Épica: EP-3 · Prioridad: Alta · Puntos: 2 · Hito: Clase 2

```
Como administrador quiero ver los registros pendientes para revisarlos.
Escenario 1: Dado registros pendientes, Cuando el admin lista, Entonces ve solo los pendientes con empleado, proyecto y horas.
Escenario 2 (permiso): Dado un empleado, Cuando intenta listar, Entonces recibe 'Acción solo para administrador' sin leer la BD.
```
Subtareas:
- DAO listar_pendientes
- Servicio con exigir_admin
- Opción de menú admin
- Prueba de permiso

#### HU-04 · Aprobar un registro pendiente
- Épica: EP-3 · Prioridad: Alta · Puntos: 3 · Hito: Clase 2

```
Como administrador quiero aprobar un registro para que cuente en el resumen.
Escenario 1: Dado un registro pendiente, Cuando el admin aprueba, Entonces pasa a 'aprobado' y se guarda revisor y fecha.
Escenario 2 (ya revisado): Dado un registro aprobado o rechazado, Cuando se intenta aprobar, Entonces se rechaza sin cambios.
Escenario 3 (concurrencia): Dados dos aprobaciones simultáneas, Entonces solo una se aplica (UPDATE condicional).
```
Subtareas:
- Método de dominio aprobar
- UPDATE condicional por estado en DAO
- Servicio aprobar_registro
- Pruebas de transición y de doble aprobación

#### HU-05 · Rechazar un registro con motivo obligatorio
- Épica: EP-3 · Prioridad: Alta · Puntos: 3 · Hito: Clase 2

```
Como administrador quiero rechazar un registro indicando el motivo para que el empleado lo corrija.
Escenario 1: Dado un registro pendiente, Cuando el admin rechaza con motivo 'Horas sin respaldo', Entonces estado 'rechazado' y se guarda motivo, revisor y fecha.
Escenario 2 (sin motivo): Dado un rechazo sin motivo o solo espacios, Entonces se rechaza la operación y el registro sigue pendiente.
Escenario 3: Dado un motivo de más de 255 caracteres, Entonces se rechaza.
```
Subtareas:
- validar_motivo en dominio
- Método rechazar
- Servicio rechazar_registro
- Pruebas con y sin motivo

#### HU-06 · Corregir y reenviar un registro rechazado
- Épica: EP-3 · Prioridad: Alta · Puntos: 3 · Hito: Clase 2

```
Como empleado quiero corregir un registro rechazado para volver a enviarlo.
Escenario 1: Dado un registro propio rechazado, Cuando corrige horas y descripción, Entonces vuelve a 'pendiente' y se limpia el motivo.
Escenario 2 (ajeno): Dado un registro de otro empleado, Cuando intenta corregirlo, Entonces 'No existe un registro tuyo con ese ID'.
Escenario 3 (estado): Dado un registro pendiente o aprobado, Cuando intenta corregirlo, Entonces 'Solo se corrigen registros rechazados'.
```
Subtareas:
- Método corregir
- Servicio corregir_rechazado con propiedad
- Opción de menú empleado
- Pruebas de los 3 escenarios

#### HU-07 · Proteger los registros aprobados
- Épica: EP-3 · Prioridad: Alta · Puntos: 2 · Hito: Clase 2

```
Como administrador quiero que un registro aprobado no se pueda alterar para conservar la decisión.
Escenario 1: Dado un registro aprobado, Cuando se intenta corregir, rechazar o aprobar de nuevo, Entonces se rechaza y los datos no cambian.
```
Subtareas:
- Reglas de transición en dominio
- Prueba de inmutabilidad en BD

#### HU-08 · Cerrar un proyecto sin registros pendientes
- Épica: EP-4 · Prioridad: Alta · Puntos: 5 · Hito: Clase 3

```
Como administrador quiero cerrar un proyecto para dar por terminado su trabajo.
Escenario 1: Dado un proyecto activo sin pendientes, Cuando el admin cierra, Entonces estado 'cerrado'.
Escenario 2 (pendientes): Dado un proyecto con pendientes, Cuando intenta cerrar, Entonces se rechaza con la cantidad de pendientes y sigue activo.
Escenario 3 (rechazados): Dado un proyecto con solo rechazados y aprobados, Entonces el cierre procede.
Escenario 4 (permiso): Dado un empleado, Cuando intenta cerrar, Entonces permiso denegado.
```
Subtareas:
- ProyectoDAO.cerrar con NOT EXISTS de pendientes
- Servicio cerrar_proyecto con exigir_admin
- Opción 7 del menú de proyectos
- Pruebas de los 4 escenarios

#### HU-09 · Bloquear cambios después del cierre
- Épica: EP-4 · Prioridad: Alta · Puntos: 5 · Hito: Clase 3

```
Como administrador quiero que un proyecto cerrado quede protegido.
Escenario 1: Dado un proyecto cerrado, Cuando se intenta registrar horas, corregir, aprobar, rechazar, asignar o quitar empleados o eliminar el proyecto, Entonces cada acción se rechaza con 'El proyecto está cerrado'.
```
Subtareas:
- Bloqueo en servicios de tiempo
- Bloqueo en eliminar/asignar/quitar empleado
- Pruebas de 5 bloqueos y de protección heredada

#### HU-10 · Resumen de horas aprobadas por empleado
- Épica: EP-4 · Prioridad: Alta · Puntos: 3 · Hito: Clase 3

```
Como administrador quiero un resumen de horas aprobadas para evaluar el proyecto.
Escenario 1: Dado un proyecto con registros de distintos estados, Cuando pide el resumen, Entonces suma solo las aprobadas por empleado y el total.
Escenario 2: Dado un empleado sin aprobadas, Entonces aparece con 0.
Escenario 3 (permiso): Dado un empleado, Entonces permiso denegado.
```
Subtareas:
- Consulta resumen_aprobado_por_empleado
- Servicio resumen_proyecto
- Opción de menú admin
- Pruebas con pendientes, rechazadas y aprobadas

#### HU-11 · Consultas disponibles tras el cierre
- Épica: EP-4 · Prioridad: Media · Puntos: 1 · Hito: Clase 3

```
Como administrador quiero seguir consultando horas y resumen de un proyecto cerrado.
Escenario 1: Dado un proyecto cerrado, Cuando consulta resumen o listado, Entonces los datos siguen disponibles.
```
Subtareas:
- Prueba de lectura tras el cierre

#### HU-12 · Permisos por rol en la capa de servicios
- Épica: EP-5 · Prioridad: Alta · Puntos: 3 · Hito: Clase 3

```
Como responsable del sistema quiero que los permisos se validen en servicios y no solo en el menú.
Escenario 1: Dado un empleado que escribe a mano una opción de admin, Entonces permiso denegado y la BD no cambia.
Escenario 2: Dado un usuario sin sesión, Entonces se exige iniciar sesión.
```
Subtareas:
- exigir_sesion / exigir_admin en cada servicio nuevo
- Pruebas de acceso por rol

#### HU-13 · Persistencia en SQLite y en MySQL/MariaDB
- Épica: EP-5 · Prioridad: Alta · Puntos: 5 · Hito: Clase 3

```
Como equipo queremos que los estados se guarden igual en ambos motores.
Escenario 1: Dado DB_ENGINE=sqlite o mysql en .env, Cuando se ejecutan los casos mínimos, Entonces los resultados coinciden.
Escenario 2 (reinicio): Dado un cierre y registros guardados, Cuando se reinicia el programa y se consulta, Entonces los estados persisten.
```
Subtareas:
- Scripts SQL de ambos motores (crear_bd + migración)
- prueba_u4_motores.py (SQLite hecho)
- Ejecutar prueba_u4_motores.py en MySQL/MariaDB y adjuntar evidencia
- Ejecutar --reinicio en ambos motores

#### HU-14 · Migración de una BD existente
- Épica: EP-5 · Prioridad: Media · Puntos: 2 · Hito: Clase 2

```
Como equipo queremos actualizar una BD anterior sin perder datos.
Escenario 1: Dada una BD con registros previos, Cuando se ejecuta crear_bd, Entonces se agregan las columnas nuevas y los registros antiguos quedan 'pendiente' y los proyectos 'activo'.
```
Subtareas:
- _agregar_columnas_faltantes
- Prueba de migración con BD antigua

### Tareas de documentación y entrega

| Épica | Tarea | Prioridad | Puntos | Hito |
|---|---|---|---|---|
| EP-1 | Definir 3 procesos (1 existente, 2 nuevos) | Alta | 2 | Clase 1 |
| EP-1 | Redactar RF/RNF con prioridad y criterios | Alta | 3 | Clase 1 |
| EP-2 | BPMN 1: Registrar horas | Alta | 2 | Clase 1 |
| EP-2 | BPMN 2: Revisar y corregir horas | Alta | 2 | Clase 2 |
| EP-2 | BPMN 3: Cerrar proyecto y resumen | Alta | 2 | Clase 3 |
| EP-2 | Diagrama de casos de uso integrado | Alta | 2 | Clase 2 |
| EP-2 | Diagrama de clases UML | Alta | 3 | Clase 2 |
| EP-2 | Modelo físico de BD y scripts SQLite/MySQL | Alta | 3 | Clase 2 |
| EP-6 | README actualizado (instalación, .env, ejecución, pruebas) | Media | 1 | Clase 3 |
| EP-6 | Ramas feature/*, PR con revisión y merge (sin push directo a main) | Alta | 2 | Clase 3 |
| EP-6 | Ficha técnica (portada, diagramas, pruebas) | Alta | 3 | Clase 3 |
| EP-6 | Revisión crítica de una sugerencia de IA (Docs/uso_ia.md) | Media | 1 | Clase 3 |
| EP-6 | Preparar defensa individual | Alta | 2 | Clase 3 |

## 4. Sprint de 2 semanas
La evaluación pide trabajo en tres clases; lo organizamos como **un sprint de 2 semanas con 3 hitos**.

1. En **Backlog → Crear sprint**; nómbralo `Sprint 1 · Evolución EcoTech`.
2. **Meta del sprint:** "Entregar y probar la revisión/corrección de horas y el cierre de proyecto con resumen, con persistencia verificada en SQLite y MySQL, documentación y defensa".
3. **Fechas:** pon las fechas reales en que trabajaste (inicio y fin con 14 días de diferencia). No inventes fechas: el historial de Jira queda registrado y el docente puede compararlo con tus commits.
4. Arrastra al sprint todas las historias, RF/RNF y tareas (el CSV ya trae `Sprint 1`). Capacidad: 70 puntos en total (42 de historias + 28 de documentación).
5. **Hitos** (etiquetas `clase1`, `clase2`, `clase3`):
   - Clase 1: procesos, RF/RNF, BPMN 1, HU-01.
   - Clase 2: HU-02 a HU-07, HU-14, BPMN 2, casos de uso, clases, modelo físico.
   - Clase 3: HU-08 a HU-13, BPMN 3, README, ramas/PR, ficha técnica, uso de IA, defensa.
6. **Iniciar sprint** y mueve las tarjetas por las columnas *Por hacer → En curso → Listo* a medida que trabajes.

## 5. Estado real al día de hoy (17-12-2026)
- Implementado y probado en SQLite: HU-01 a HU-12 y HU-14 (marcadas *Done* en el CSV).
- En curso: HU-13 (queda ejecutar `prueba_u4_motores.py` en MySQL/MariaDB y `--reinicio`).
- Por hacer: tareas DOC (diagramas ya generados: pásalas a *Done* cuando los subas; ficha técnica, ramas/PR, defensa).
- Honestidad del tablero: si el sprint se hizo en pocos días, **no** simules dos semanas de burndown. Explica en la defensa que el tablero se armó al final para ordenar el trabajo.

## 6. Cierre del sprint (para la ficha)
1. **Completar sprint** cuando las tarjetas estén en *Listo*.
2. Captura de pantalla del tablero y del backlog con épicas, historias y puntos (va en la ficha o en el ZIP).
3. Copia la URL del proyecto y escríbela en la portada de la ficha técnica.
