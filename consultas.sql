-- Base de datos y tabla externa (Amazon Athena)
CREATE DATABASE linaje;

CREATE EXTERNAL TABLE linaje.eventos (
  sesion_id string,
  paso int,
  pantalla string,
  dispositivo string,
  duracion_seg int,
  abandono int
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
LOCATION 's3://NOMBRE-DE-TU-BUCKET/datos/'
TBLPROPERTIES ('skip.header.line.count'='1');

-- Consulta 1: abandono por pantalla
SELECT paso, pantalla,
       COUNT(*) AS visitas,
       SUM(abandono) AS abandonos,
       ROUND(100.0 * SUM(abandono) / COUNT(*), 1) AS pct_abandono
FROM linaje.eventos
GROUP BY paso, pantalla
ORDER BY paso;

-- Consulta 2: tiempo promedio por pantalla
SELECT pantalla, ROUND(AVG(duracion_seg), 1) AS promedio_seg
FROM linaje.eventos
GROUP BY pantalla
ORDER BY promedio_seg DESC;

-- Consulta 3: abandono por dispositivo (proporción de VISITAS a pantalla que terminan en abandono)
SELECT dispositivo, ROUND(100.0 * SUM(abandono) / COUNT(*), 1) AS pct_abandono
FROM linaje.eventos
GROUP BY dispositivo;

-- Consulta 3b: abandono por dispositivo, medido por SESIÓN
-- (abandono = 1 solo en la última fila de una sesión que abandona)
WITH sesiones AS (
  SELECT sesion_id,
         MAX(dispositivo) AS dispositivo,
         MAX(abandono) AS abandono
  FROM linaje.eventos
  GROUP BY sesion_id
)
SELECT dispositivo,
       COUNT(*) AS sesiones,
       SUM(abandono) AS sesiones_que_abandonan,
       ROUND(100.0 * SUM(abandono) / COUNT(*), 1) AS pct_abandono_sesion
FROM sesiones
GROUP BY dispositivo;

-- Limpieza (DROP elimina solo metadatos de Athena; los archivos y el bucket de S3 se eliminan aparte)
DROP TABLE IF EXISTS linaje.eventos;
DROP DATABASE IF EXISTS linaje;
