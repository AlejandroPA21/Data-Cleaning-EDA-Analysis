# Mantenimiento Predictivo IoT – Industrias Metalmecánicas del Norte

Análisis de datos de sensores IoT de 12 máquinas críticas para identificar patrones de fallo.

---

## Archivos del proyecto

```
tarea3P/
├── README.md
├── fase1_limpieza.py               # Script de limpieza de datos
├── fase2_eda.py                    # Script de análisis exploratorio
├── sensores_limpios.csv            # Dataset limpio (entregable)
├── Production_RawDataSet (1).csv   # Dataset original (no modificar)
└── graficas/                       # Gráficas generadas por fase2_eda.py
    ├── 01_missing_values.png
    ├── 02_histogramas.png
    ├── 03_boxplot_global.png
    ├── 04_boxplot_temp_maquina.png
    ├── 05_boxplot_vibracion_estado.png
    ├── 06_heatmap_correlacion.png
    ├── 07_estado_por_maquina.png
    └── 08_serie_temporal_temp.png
```

---

## Requisitos

Python 3.8+ con las siguientes librerías:

```bash
pip install pandas matplotlib seaborn
```

---

## Cómo correr los scripts

### Paso 1 – Limpieza de datos (Fase 1)

```bash
python fase1_limpieza.py
```

- Lee `Production_RawDataSet (1).csv`
- Resuelve 10 problemas de calidad (outliers, nulos, fechas, categorías, etc.)
- Genera `sensores_limpios.csv`

### Paso 2 – Análisis exploratorio (Fase 2)

```bash
python fase2_eda.py
```

- Lee `sensores_limpios.csv`
- Genera todas las gráficas en la carpeta `graficas/`
- Imprime estadísticas descriptivas, matriz de correlación y reporte de nulos en consola

> Correr siempre en este orden. Si `sensores_limpios.csv` no existe, el Paso 2 falla.

---

## Problemas resueltos en la limpieza (Fase 1)

| # | Problema | Solución |
|---|---|---|
| P1 | Valores centinela (`999`, `99.9`) | Filtro de rangos físicos → NaN → interpolación |
| P2 | Valores imposibles (`-88.5`, `10000000`) | Mismos rangos físicos → NaN → interpolación |
| P3 | Nulos textuales (`"null"`, vacíos) | `na_values` en carga + `ffill` + interpolación |
| P4 | Fechas imposibles (años 2035, 2045) | `to_datetime(errors='coerce')` → interpolación |
| P5 | Columna `time stamp` redundante | Eliminada con `df.drop()` |
| P6 | IDs de máquina inconsistentes (`M04D`) | `str.extract(r'(M\d{2})')` |
| P7 | Lotes con separadores incorrectos (`LOTx001`, `LOT/001`) | `str.extract` + reconstrucción `"LOT-NNN"` |
| P8 | Técnicos con valores corruptos (`zzzzzzzz`, `N/A`) | Detección por caracteres + `ffill` |
| P9 | Potencia físicamente implausible (`0.0001 kW`) | Bound inferior `0.1 kW` → interpolación |
| P10 | Categorías no estandarizadas en `inspectedby` | `dict.map()` a vocabulario canónico |

---

## Gráficas generadas (Fase 2)

| Archivo | Contenido |
|---|---|
| `01_missing_values.png` | Valores nulos por columna |
| `02_histogramas.png` | Distribución de los 4 sensores con media y mediana |
| `03_boxplot_global.png` | Boxplots globales para detección de outliers |
| `04_boxplot_temp_maquina.png` | Temperatura por máquina |
| `05_boxplot_vibracion_estado.png` | Vibración según estado operativo |
| `06_heatmap_correlacion.png` | Mapa de calor de correlación entre sensores |
| `07_estado_por_maquina.png` | Distribución de estados (OPERATIVO / FALLADO / MANTENIMIENTO) |
| `08_serie_temporal_temp.png` | Serie temporal de temperatura para cada máquina |
