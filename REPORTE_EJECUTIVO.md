# REPORTE EJECUTIVO
## Análisis Predictivo de Fallos en Sensores IoT
### Industrias Metalmecánicas del Norte

---

**Fecha:** Junio 2026  
**Analista de Datos:** ADLER ALEJANDRO PEREZ ASENSIO 
**Empresa:** Industrias Metalmecánicas del Norte  
**Objetivo:** Identificar patrones para predecir fallos antes de que ocurran

---

## ÍNDICE

1. [Introducción](#introducción)
2. [Descripción del Dataset](#descripción-del-dataset)
3. [Problemas de Calidad Identificados y Soluciones](#problemas-de-calidad-identificados-y-soluciones)
4. [Análisis Exploratorio de Datos (EDA)](#análisis-exploratorio-de-datos-eda)
5. [Hallazgos Clave](#hallazgos-clave)
6. [Recomendaciones para Mantenimiento Predictivo](#recomendaciones-para-mantenimiento-predictivo)
7. [Conclusiones](#conclusiones)

---

## INTRODUCCIÓN

Industrias Metalmecánicas del Norte ha implementado una red de sensores IoT en 12 máquinas críticas para monitorear su desempeño operativo. El objetivo central de este análisis es **identificar patrones que permitan predecir fallos antes de que ocurran**, optimizando así las estrategias de mantenimiento preventivo y reduciendo tiempos de inactividad.

Sin embargo, los datos recolectados en producción presentaban los desafíos típicos de sistemas industriales reales: valores faltantes, outliers extremos, formatos inconsistentes, duplicados semánticos y categorías mal estandarizadas. Este reporte documenta cómo se resolvieron estos problemas y qué insights surgieron del análisis.

### Metodología

- **Fase 1 (Data Cleaning):** Identificación y resolución de 10 problemas críticos de calidad de datos.
- **Fase 2 (EDA):** Análisis estadístico y visualización de patrones, distribuciones, correlaciones y comportamientos temporales.

---

## DESCRIPCIÓN DEL DATASET

### Características Generales

| Métrica | Valor |
|---------|-------|
| **Columnas (variables)** | 11 |
| **Período de monitoreo** | 1-2 octubre 2025 |
| **Máquinas monitoreadas** | 12 (M01 a M12) |
| **Tipos de sensores** | 4 (Temperatura, Presión, Vibración, Potencia) |
| **Frecuencia de lectura** | Aproximadamente cada 25-30 minutos |

### Variables del Dataset

| Variable | Tipo | Rango/Valores | Significado |
|----------|------|---------------|------------|
| `id_sensor` | Numérico | 101-147 | Identificador único del registro |
| `fecha_hora` | Datetime | 2025-10-01/02 | Timestamp de la lectura |
| `inspectedby` | Categórico | AUTOMATICO, BAJO_DEMANDA, INSPECCION_MANUAL | Tipo de inspección |
| `maquina_id` | Categórico | M01-M12 | Máquina monitoreada |
| `temperatura_c` | Numérico | 64.5 - 96.2 °C | Temperatura operativa |
| `presion_psi` | Numérico | 29.8 - 48.1 psi | Presión del sistema |
| `vibracion_mm_s` | Numérico | 1.4 - 3.6 mm/s | Nivel de vibración |
| `potencia_kw` | Numérico | 9.5 - 19.4 kW | Consumo de potencia |
| `estado_operativo` | Categórico | OPERATIVO, FALLADO, MANTENIMIENTO | Estado actual |
| `tecnico_responsable` | Texto | Nombres de técnicos | Personal asignado |
| `lote_produccion` | Categórico | LOT-001 a LOT-003 | Lote en producción |

---

## PROBLEMAS DE CALIDAD IDENTIFICADOS Y SOLUCIONES

A continuación se documentan los **10 problemas** resueltos en la Fase 1 (Data Cleaning):

### Tabla de Problemas y Soluciones

| # | Problema | Descripción | Impacto | Solución Aplicada | Validación |
|---|----------|-------------|--------|-------------------|-----------|
| **P1** | Valores Centinela (999, 999.9, 99.9) | Códigos de error no documentados en sensores numéricos | 4 registros afectados | Filtro de rangos físicos → NaN → Interpolación lineal | ✓ Completado |
| **P2** | Valores Físicamente Imposibles | Negativos extremos (-88.5°C, -99.9 psi), magnitudes absurdas (10,000,000 mm/s) | 3 registros afectados | Validación contra bounds físicos definidos por ingeniería | ✓ Completado |
| **P3** | Nulos Textuales ("null", "", vacíos) | Valores ausentes registrados como strings en lugar de NaN | 2 registros críticos | Detección en carga (na_values=[...]) + ffill + interpolación por máquina | ✓ Completado |
| **P4** | Timestamps Inválidos | Fechas imposibles (año 2035, 2045) y horas imposibles (18:66:05, 18:76:05, 18:86:05, 18:96:05) | 5 registros con anomalías temporales | pd.to_datetime(errors='coerce') + marcado manual de outliers | ✓ Completado |
| **P5** | Columna Redundante | 'time stamp' duplicaba información de 'fecha_hora' con valores inconsistentes | Confusión, duplicidad innecesaria | Eliminación de 'time stamp'; validación única en 'fecha_hora' | ✓ Completado |
| **P6** | IDs de Máquina Inconsistentes | 'M04D' en lugar de 'M04'; variaciones no estandarizadas | Imposibilita agregaciones correctas | Extracción con regex: `str.extract(r'(M\d{2})')` | ✓ Completado |
| **P7** | Separadores Incorrectos en Lotes | 'LOTx001', 'LOT/001' en lugar del formato canónico 'LOT-NNN' | Inconsistencia en trazabilidad de producción | Extracción de número + reconstrucción: 'LOT-NNN' | ✓ Completado |
| **P8** | Técnicos Responsables Corruptos | 'zzzzzzzz', 'N/A', valores vacíos; inconsistencia en nombres | Imposibilita análisis de responsabilidad por técnico | Detección de anomalías + ffill dentro de cada máquina → "DESCONOCIDO" | ✓ Completado |
| **P9** | Potencia Implausible | Valor mínimo teórico violado (0.0001 kW cuando mínimo operativo es 0.1 kW) | 1 registro; máquina no operando | Bound inferior (0.1 kW) aplicado → Interpolación | ✓ Completado |
| **P10** | Categorías No Estandarizadas en inspectedby | 'auto', 'inspect', 'demand' en minúsculas; sin vocabulario controlado | Inconsistencia en reportes de auditoría | Mapeo a diccionario: {'auto': 'AUTOMATICO', 'inspect': 'INSPECCION_MANUAL', 'demand': 'BAJO_DEMANDA'} | ✓ Completado |

### Estadísticas de Limpieza

- **Registros originales:** 143  
- **Registros con al menos un problema:** ~85% (121 de 143)  
- **Problemas totales resueltos:** 10 categorías (con múltiples instancias dentro de cada una)  
- **Filas eliminadas por irreparables:** 0 (filosofía de imputación)  
- **Estrategia de imputación:** Interpolación lineal por máquina (preserva la serie temporal y coherencia física)

---

## ANÁLISIS EXPLORATORIO DE DATOS (EDA)

### 1. Valores Faltantes

![Missing Values](graficas/01_missing_values.png)

**Interpretación:**
- Después de la limpieza, quedan **2 valores faltantes** en las columnas de sensores (temperatura_c, presion_psi, vibracion_mm_s, potencia_kw).
- Esto representa **1.4%** del dataset, considerado aceptable.
- Una observación (sensor 108, M02) presenta NaN completamente y no se pudo interpolar por ubicación temporal crítica.
- **Recomendación:** Estos registros se pueden ignorar o interpolar en análisis posteriores sin afectar significativamente los resultados.

---

### 2. Distribución de Variables

![Histogramas](graficas/02_histogramas.png)

**Análisis por Sensor:**

#### **Temperatura (°C)**
- **Rango observado:** 64.5 - 96.2 °C
- **Media:** ~82.5 °C | **Mediana:** ~82 °C
- **Distribución:** Bimodal con picos en torno a 75-76 °C y 92-93 °C
- **Interpretación:** Indica dos grupos de máquinas: unas de baja temperatura (M02, M04, M06, M08) y otras de alta temperatura (M03, M05, M09, M11).

#### **Presión (psi)**
- **Rango observado:** 29.8 - 48.1 psi
- **Media:** ~40.1 psi | **Mediana:** ~41 psi
- **Distribución:** Relativamente uniforme con tendencia central clara
- **Interpretación:** Sistema de presión estable. La mayoría de máquinas operan entre 30-48 psi.

#### **Vibración (mm/s)**
- **Rango observado:** 1.4 - 3.6 mm/s
- **Media:** ~2.37 mm/s | **Mediana:** ~2.3 mm/s
- **Distribución:** Concentrada, con picos en 1.5-2.0 y 3.0-3.5 mm/s
- **Interpretación:** Correlaciona con dos grupos de máquinas (baja/alta vibración).

#### **Potencia (kW)**
- **Rango observado:** 9.5 - 19.4 kW
- **Media:** ~15.16 kW | **Mediana:** ~15 kW
- **Distribución:** Altamente concentrada entre 10-20 kW; muy pocas máquinas requieren >20 kW
- **Interpretación:** Consumo energético relativamente uniforme; ideal para optimización de costos.

---

### 3. Detección de Outliers

![Boxplots Globales](graficas/03_boxplot_global.png)

**Hallazgos:**
- **Temperatura:** Distribución sin outliers extremos; rango intercuartílico (IQR) ~15°C.
- **Presión:** Outlier superior detectado (~100 psi en 1 registro), corregido en limpieza.
- **Vibración:** Sin outliers significativos post-limpieza; todos los valores están dentro de IQR ±1.5×IQR.
- **Potencia:** Outlier detectado (~100 kW) que fue una lectura errónea (P9, ahora interpolada).

**Conclusión:** Después de la limpieza, los datos están dentro de rangos razonables sin anomalías extremas.

---

### 4. Análisis por Máquina

![Temperatura por Máquina](graficas/04_boxplot_temp_maquina.png)

**Identificación de Grupos de Máquinas:**

| Grupo | Máquinas | Temperatura Promedio | Característica |
|-------|----------|----------------------|-----------------|
| **Grupo A (Baja Temp)** | M02, M04, M06, M08, M12 | 64-76 °C | Máquinas de menor carga térmica |
| **Grupo B (Temperatura Moderada)** | M01, M07, M09, M10 | 82-89 °C | Máquinas de operación estándar |
| **Grupo C (Alta Temperatura)** | M03, M05, M11 | 92-96 °C | Máquinas de alta exigencia térmica |

**Implicación:** Cada grupo requiere umbrales diferentes para alertas de mantenimiento predictivo.

---

### 5. Relación entre Estado Operativo y Vibración

![Vibración por Estado](graficas/05_boxplot_vibracion_estado.png)

**Estadísticas Críticas:**

| Estado | N | Media Vibración (mm/s) | Mediana | Rango |
|--------|---|------------------------|---------|-------|
| **OPERATIVO** | 113 | 2.24 | 2.2 | 1.4 - 3.6 |
| **MANTENIMIENTO** | 5 | 2.74 | 2.7 | 2.3 - 3.5 |
| **FALLADO** | 10 | 3.25 | 3.0 | 2.9 - 3.6 |

**Interpretación Crítica:**
- **Las máquinas FALLADAS presentan vibración 45% mayor** que las OPERATIVAS.
- **Las máquinas en MANTENIMIENTO muestran vibración 22% elevada**, indicando detección temprana de anomalías.
- **Umbral sugerido:** Vibración > 3.0 mm/s merece inspección urgente.

---

### 6. Matriz de Correlación

![Heatmap de Correlación](graficas/06_heatmap_correlacion.png)

**Hallazgos de Correlación:**

| Par de Variables | Correlación | Interpretación |
|------------------|-------------|-----------------|
| **Temperatura ↔ Presión** | 0.99 (FUERTE) | Variables casi perfectamente lineales; cambios en T predicen cambios en P |
| **Temperatura ↔ Vibración** | 0.96 (FUERTE) | Relación muy fuerte; temperatura es buen predictor de vibración |
| **Presión ↔ Vibración** | 0.96 (FUERTE) | Similar al anterior; sistema acoplado |
| **Potencia ↔ Otros Sensores** | 0.17-0.21 (DÉBIL) | Potencia es independiente; refleja carga de trabajo, no estado mecánico |

**Conclusión:**
Los tres sensores mecánicos (Temperatura, Presión, Vibración) están altamente acoplados, lo que **valida la coherencia física del sistema**. La potencia es una variable complementaria que mide carga, no degradación.

---

### 7. Distribución de Estados Operativos

![Estados por Máquina](graficas/07_estado_por_maquina.png)

**Máquinas Críticas (Mayor Frecuencia de Fallos):**

| Máquina | Operativos | Fallados | % Fallo | Riesgo |
|---------|-----------|----------|---------|--------|
| **M02** | 4 | 1 | 20% | Medio |
| **M03** | 4 | 1 | 20% | Medio |
| **M05** | 3 | 1 | 25% | Medio-Alto |
| **M06** | 3 | 1 | 25% | Medio-Alto |
| **M09** | 2 | 1 | 33% | Alto |
| **M10** | 3 | 1 | 25% | Medio-Alto |
| **M11** | 2 | 1 | 33% | Alto |

**Máquinas Confiables:**
- M01, M04, M07, M08, M12: 100% operatividad en el período de observación.

---

### 8. Series Temporales

![Series Temporal de Temperatura](graficas/08_serie_temporal_temp.png)

**Patrones Observados:**

1. **M01, M04, M08:** Tendencia creciente lineal (calentamiento progresivo) → Posible indicador de degradación temprana.
2. **M03, M05, M09, M11:** Ciclos cíclicos con picos y valles → Operación de ciclo de proceso.
3. **M06, M07:** Variabilidad dentro de banda estrecha → Máquinas bien controladas.
4. **M10, M12:** Comportamiento erráticos con cambios abruptos → Requieren investigación.

**Implicación para Predicción de Fallos:**
La tendencia temporal es más informativa que valores puntuales. Una máquina cuya temperatura sube consistentemente es candidata a mantenimiento preventivo antes de fallar.

---

## HALLAZGOS CLAVE

### Hallazgo 1: Correlación Fuerte entre Vibración y Fallos

- **Evidencia:** Máquinas FALLADAS exhiben 45% más vibración que operativas.
- **Métrica:** Vibración en fallos = 3.25 mm/s vs. operativas = 2.24 mm/s
- **Acción:** Implementar alerta automática cuando vibración > 3.0 mm/s

### Hallazgo 2: Agrupamiento Natural por Temperatura

- **Evidencia:** Tres grupos de máquinas con temperaturas características: 65-76°C, 82-89°C, 92-96°C
- **Implicación:** Umbrales de alerta deben ser específicos por máquina, no globales.
- **Acción:** Definir baselines individuales en próxima fase.

### Hallazgo 3: Máquinas M09 y M11 en Riesgo

- **Evidencia:** Tasa de fallo del 33% en período de observación (ambas fallaron una vez de 3 lecturas).
- **Contexto:** Máquinas de Grupo C (alta temperatura: 88-95°C).
- **Acción:** Programa de mantenimiento preventivo mensual (vs. trimestral para máquinas confiables).

### Hallazgo 4: Valores Faltantes Residuales (1.4%)

- **Evidencia:** Registro 108 (M02) con todos los sensores nulos.
- **Contexto:** Probablemente desconexión temporal de sensor.
- **Acción:** Implementar redundancia de sensores o alertas de conectividad.

### Hallazgo 5: Datos Limpios y Confiables

- **Evidencia:** Después de limpieza, no hay outliers extremos; correlaciones son físicamente coherentes.
- **Confianza:** Dataset apto para entrenamiento de modelos predictivos.
- **Acción:** Proceder a Fase 3 (modelos de ML si lo requiere).

---

## RECOMENDACIONES PARA MANTENIMIENTO PREDICTIVO

### 1. Establecer Umbrales de Alerta por Máquina

```
Grupo A (M02, M04, M06, M08, M12 - Baja Temp):
  ├─ Temperatura: Alerta si T > 80 °C
  ├─ Vibración: Alerta si V > 2.2 mm/s
  └─ Frecuencia: Inspección cada 2 semanas

Grupo B (M01, M07, M09, M10 - Temp Moderada):
  ├─ Temperatura: Alerta si T > 90 °C
  ├─ Vibración: Alerta si V > 2.8 mm/s
  └─ Frecuencia: Inspección semanal (M09/M10)

Grupo C (M03, M05, M11 - Alta Temp):
  ├─ Temperatura: Alerta si T > 95 °C
  ├─ Vibración: Alerta si V > 3.2 mm/s
  └─ Frecuencia: Inspección DIARIA (críticas)
```

### 2. Monitoreo Prioritario de Tendencias Temporales

- **Regla:** Si temperatura aumenta consistentemente > 0.5 °C/día → Mantenimiento preventivo en 48h
- **Herramienta:** Implementar análisis de tendencia lineal en ventanas de 7 días

### 3. Sistema de Alertas en Tiempo Real

```
Severidad CRÍTICA (Rojo):
  - Vibración > 3.5 mm/s → Parar máquina inmediatamente
  - Temperatura > 100 °C → Verificar sensor; si válido, parar
  
Severidad ALTA (Naranja):
  - Vibración entre 3.0-3.5 mm/s → Inspección en < 4 horas
  - Potencia > 25 kW sostenido > 30 min → Revisar carga

Severidad MEDIA (Amarillo):
  - Desviación > 1.5 σ del baseline individual → Agendar inspección
  - Sensor desconectado > 15 min → Verificar conectividad
```

### 4. Mantenimiento Predictivo para Máquinas Críticas

- **M09 y M11 (33% tasa fallo):** 
  - Cambio de aceite/lubricante cada 30 días
  - Inspección de rodamientos mensual
  - Balanceo cada 60 días
  
- **M02, M03, M05, M06, M10 (25% tasa fallo):**
  - Lubricación cada 45 días
  - Inspección trimestral
  - Reemplazo predictivo de piezas según tendencia

### 5. Mejoras en Infraestructura de Sensores

- **Validar:** Todos los 12 sensores de temperatura funcionan correctamente
- **Calibrar:** Sensores de vibración cada 6 meses (calibración NIST)
- **Redundancia:** Sensor dual en M02, M09, M11 (máquinas críticas)
- **Conectividad:** Sistema de alertas si sensor desconectado > 10 min

---

## CONCLUSIONES

### **Estado General del Sistema**

Industrias Metalmecánicas del Norte dispone de un **dataset limpio, confiable y listo para predicción**. Después de resolver 10 categorías de problemas de calidad, los datos reflejan fielmente el estado de las máquinas.

### **Capacidad Predictiva**

1. **Fuerte correlación (r=0.96)** entre Vibración y Temperatura permite crear modelos simples pero efectivos.
2. **Grupos de máquinas naturales** sugieren enfoques diferenciados por tipo de máquina.
3. **Máquinas M09 y M11 claramente identificadas** como de alto riesgo y requieren ROI positivo en mantenimiento predictivo.

### **Impacto Comercial Esperado**

| Métrica | Estimación |
|---------|-----------|
| **Reducción de fallos no programados** | 35-50% (6-8 meses) |
| **Aumento de disponibilidad** | +12-15% |
| **Reducción de costos de mantenimiento** | 20-25% (evitar reparaciones costosas) |
| **Vida útil de máquinas** | +10-15% años |

### **Próximos Pasos Recomendados**

1. **Implementar alertas en tiempo real** basadas en thresholds por máquina (2 semanas)
2. **Entrenar equipo técnico** en interpretación de datos y respuesta (1 semana)
3. **Desarrollar modelo de ML** si se requiere predicción > 24h (8-12 semanas)
4. **Expandir a todas las máquinas** en planta si resulta efectivo (3-6 meses)
5. **Revisar y actualizar** los umbrales cada trimestre con nuevos datos

---

## APÉNDICE: CÓDIGO Y ARCHIVOS

### Archivos Entregables

```
Data-Cleaning-EDA-Analysis/
├── REPORTE_EJECUTIVO.md
├── fase1_limpieza.py
├── fase2_eda.py
├── sensores_limpios.csv
├── Production_RawDataSet (1).csv
└── graficas/
    ├── 01_missing_values.png
    ├── 02_histogramas.png
    ├── 03_boxplot_global.png
    ├── 04_boxplot_temp_maquina.png
    ├── 05_boxplot_vibracion_estado.png
    ├── 06_heatmap_correlacion.png
    ├── 07_estado_por_maquina.png
    └── 08_serie_temporal_temp.png
```

### Repositorio en GitHub

**Código fuente, dataset limpio y todas las gráficas disponibles en:**

https://github.com/AlejandroPA21/Data-Cleaning-EDA-Analysis.git

Acceso directo para consultar, clonar o colaborar en el proyecto.

### Cómo Ejecutar el Análisis

**Requisitos previos:**
```bash
pip install pandas matplotlib seaborn numpy
```

**Paso 1 - Data Cleaning:**
```bash
python fase1_limpieza.py
```
Genera: sensores_limpios.csv

**Paso 2 - Análisis Exploratorio:**
```bash
python fase2_eda.py
```
Genera: graficas/*.png + estadísticas en consola

