# Análisis de abandono en Linaje Tattoo App con AWS

**Autora:** Javiera Francisca Valverde Jara, Diseñadora UX/UI y de Producto Digital Junior
**Herramientas:** Python, Amazon S3, Amazon Athena, SQL
**Fecha:** 2 de diciembre de 2026

> ⚠️ **Aclaración importante:** los datos de este proyecto son **simulados**. Los generé con un script de Python para practicar el método de análisis. Los resultados no corresponden a usuarios reales de la app, y lo que demuestra este informe es el flujo de trabajo, no hallazgos de mercado.

## Resumen

En el flujo de agendamiento de Linaje Tattoo App, la pantalla **Elegir fecha** concentra el mayor abandono: **44,2%** de las sesiones que llegan a ella (126 de 285). Solo 159 de 500 sesiones (32%) alcanzan *Confirmar cita*, y 151 (30,2%) llegan hasta el final del flujo sin abandonar, porque 8 abandonan en esa última pantalla. Se recomienda rediseñar el selector de fecha y mostrar la disponibilidad del tatuador desde su perfil, y validar el cambio con un test de usabilidad con 5 personas antes de medir de nuevo el abandono.

## Objetivo

Practicar el uso de SQL y servicios de AWS para responder una pregunta de diseño: en qué punto del flujo de agendamiento las personas abandonan la app y qué decisión de diseño se desprende de ello.

## Método

1. **Generación de datos (Python).** Un script (`generar_datos.py`) crea 500 sesiones simuladas, con hasta 5 pasos por sesión: Inicio, Buscar tatuador, Perfil del tatuador, Elegir fecha y Confirmar cita. Cada fila registra la sesión, el paso, la pantalla, el dispositivo (Android o iOS), la duración en segundos y si la persona abandonó. Si abandona, la sesión termina en esa pantalla. El resultado es un CSV de unos 60 KB.
2. **Almacenamiento (Amazon S3).** El CSV se subió a un bucket privado, con el acceso público bloqueado, en la carpeta `datos/`. La carpeta `resultados/` guarda lo que Athena produce.
3. **Consulta (Amazon Athena).** Se creó una base de datos y una tabla externa que apunta al CSV en S3, y se consultó con SQL sin montar ningún servidor (ver `consultas.sql`).
4. **Interpretación.** Los resultados se tradujeron en una hipótesis y una propuesta de diseño.

**Flujo:** Python → archivo CSV → S3 → Athena (SQL) → hallazgo de diseño.

![Diagrama de arquitectura](diagrama-arquitectura.png)

**Cómo leer los datos:** cada fila del CSV es *una visita de una sesión a una pantalla*, no una sesión completa. Como la sesión termina cuando la persona abandona, las 500 sesiones generan 1.800 filas. Por eso "visitas" cuenta filas y no personas distintas, y las tablas de abajo se leen como embudo.

## Resultados

### Abandono por pantalla

| Paso | Pantalla | Visitas | Abandonos | % abandono |
|---|---|---|---|---|
| 1 | Inicio | 500 | 28 | 5,6 |
| 2 | Buscar tatuador | 472 | 88 | 18,6 |
| 3 | Perfil del tatuador | 384 | 99 | 25,8 |
| 4 | Elegir fecha | 285 | 126 | **44,2** |
| 5 | Confirmar cita | 159 | 8 | 5,0 |

![Abandono por pantalla](capturas/captura01_abandono_por_pantalla.png)

*Elegir fecha* es la pantalla con más abandono, tanto en porcentaje como en cantidad de personas. De las 285 sesiones que llegaron a ella, 126 abandonaron y 159 continuaron hasta *Confirmar cita* (32% de las 500 sesiones iniciales). De esas 159, 8 abandonaron en la última pantalla, por lo que **151 sesiones (30,2%) terminaron el flujo sin abandonar**. Como los datos no incluyen un evento explícito de reserva, no se habla de "reservas completadas".

### Tiempo promedio por pantalla

| Pantalla | Promedio (segundos) |
|---|---|
| Elegir fecha | 49,5 |
| Buscar tatuador | 48,4 |
| Perfil del tatuador | 48,3 |
| Inicio | 46,6 |
| Confirmar cita | 44,6 |

![Tiempo promedio por pantalla](capturas/captura02_tiempo_promedio.png)

Los promedios son casi iguales entre pantallas. Como la duración se generó al azar, no corresponde sacar conclusiones de esta diferencia: el problema parece estar en el abandono y no en el tiempo.

### Abandono por dispositivo

La primera consulta (`COUNT(*)` sobre filas) mide qué proporción de **visitas a pantalla** terminan en abandono. Para medir abandono **por sesión** se consolida primero cada sesión y luego se agrupa por dispositivo (ver `consultas.sql`).

| Dispositivo | Sesiones | Sesiones que abandonan | % abandono por sesión | % de visitas que terminan en abandono |
|---|---|---|---|---|
| Android | 251 | 179 | 71,3 | 20,1 |
| iOS | 249 | 170 | 68,3 | 18,7 |

![Abandono por dispositivo](capturas/captura03_abandono_por_dispositivo.png)

*La captura corresponde a la consulta por visitas (última columna).* En ambas definiciones la diferencia entre Android e iOS es pequeña (3,0 y 1,4 puntos). El dispositivo se asignó al azar en el script, así que no hay evidencia de un problema específico de un sistema operativo y no se priorizaría un rediseño distinto para cada uno. Nota: el abandono por sesión (~70%) incluye a quienes salen en cualquier paso; no es lo mismo que el 44,2% de *Elegir fecha*, que se mide sobre quienes llegan a esa pantalla.

## Hallazgo, hipótesis y propuesta

**Hallazgo:** *Elegir fecha* pierde a 44,2% de las sesiones que llegan a ella. *Perfil del tatuador* (25,8%) y *Buscar tatuador* (18,6%) también pierden usuarios, aunque en menor medida.

**Hipótesis:** las personas no conocen la disponibilidad del tatuador hasta llegar al calendario, y abandonan al descubrir que no hay horarios que les sirvan.

**Propuesta de diseño:** mostrar los horarios disponibles desde el perfil del tatuador y simplificar el selector de fecha, de modo que la persona sepa si puede agendar antes de comprometerse con el flujo.

**Cómo validarlo:**
- Test de usabilidad con 5 personas sobre el prototipo rediseñado.
- Comparar el abandono en *Elegir fecha* antes y después del cambio. Meta ilustrativa: bajarlo de 44,2% a menos de 30%.
- Revisar que el abandono en las pantallas anteriores no empeore (por ejemplo, que el perfil no pierda más usuarios por mostrar más información).

## Limitaciones

- Los datos son simulados. En el script programé una probabilidad de abandono de 40% en *Elegir fecha*, y el 44,2% observado es variación aleatoria alrededor de ese valor.
- La hipótesis no se puede confirmar con estos datos. Con datos reales habría que cruzarla con entrevistas o un test de usabilidad.
- Llegar a *Confirmar cita* no equivale a reservar: no hay un evento explícito de reserva. Se usa como aproximación (151 sesiones, 30,2%, llegan a esa pantalla y no abandonan).
- El modelo no incluye variables como el tatuador elegido, la hora de la visita o el origen del usuario.

## Servicios y costos

Se usaron S3 y Athena. Con un archivo de 60 KB, Athena cobra por datos escaneados (59,34 KB por consulta), por lo que el costo es prácticamente cero. Al terminar se eliminaron la tabla y la base de datos (`DROP`, que borra solo los metadatos de Athena) y, por separado, los archivos y el bucket de S3, para no dejar recursos activos.

## Conclusión

El proyecto muestra el recorrido completo de un análisis: generar datos con Python, almacenarlos en S3, consultarlos con SQL en Athena y convertir los resultados en una decisión de diseño con una forma concreta de validarla. Con datos reales de un producto, el mismo flujo permitiría priorizar mejoras de interfaz con respaldo cuantitativo.

## Estructura del repositorio

```
linaje-analisis-aws/
├── README.md
├── generar_datos.py
├── consultas.sql
├── diagrama-arquitectura.png
└── capturas/
    ├── captura01_abandono_por_pantalla.png
    ├── captura02_tiempo_promedio.png
    └── captura03_abandono_por_dispositivo.png
```
