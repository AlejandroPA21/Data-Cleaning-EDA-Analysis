"""
FASE 2: EDA - Sensores IoT Mantenimiento Predictivo
Genera todas las visualizaciones y estadisticas requeridas.
Salida: carpeta /graficas/ con todas las imagenes.
"""

import os
import sys

# Forzar backend sin GUI y codificacion UTF-8 (necesario en Windows)
os.environ.setdefault("MPLBACKEND", "Agg")
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# ── Configuracion general ────────────────────────────────────────────────────
os.makedirs("graficas", exist_ok=True)
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 150, "font.size": 10})

SENSOR_COLS = ["temperatura_c", "presion_psi", "vibracion_mm_s", "potencia_kw"]

# ── Carga del dataset limpio ─────────────────────────────────────────────────
df = pd.read_csv("sensores_limpios.csv", encoding="utf-8-sig", parse_dates=["fecha_hora"])
print(f"Dataset cargado: {df.shape[0]} filas x {df.shape[1]} columnas\n")


# ============================================================================
# 1. DESCRIPCION DE LOS DATOS
# ============================================================================
print("=" * 55)
print("1. DESCRIPCION DEL DATASET")
print("=" * 55)
print(df.dtypes)
print()
print(df.describe(include="all").T.to_string())
print()


# ============================================================================
# 2. MISSING VALUES
# ============================================================================
print("=" * 55)
print("2. MISSING VALUES")
print("=" * 55)
nulos = df.isnull().sum().rename("nulos")
pct   = (nulos / len(df) * 100).round(2).rename("pct_%")
print(pd.concat([nulos, pct], axis=1))
print()

# Grafica de missing values
fig, ax = plt.subplots(figsize=(8, 4))
nulos.plot(kind="bar", ax=ax, color="steelblue", edgecolor="white")
ax.set_title("Valores nulos por columna")
ax.set_ylabel("Cantidad")
ax.set_xlabel("")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("graficas/01_missing_values.png")
plt.close()
print("-> graficas/01_missing_values.png")


# ============================================================================
# 3. MEDIDAS DE TENDENCIA CENTRAL
# ============================================================================
print("=" * 55)
print("3. TENDENCIA CENTRAL - VARIABLES NUMERICAS")
print("=" * 55)
tend = df[SENSOR_COLS].agg(["mean", "median", "std", "min", "max"]).round(3)
print(tend.to_string())
print()


# ============================================================================
# 4. HISTOGRAMAS Y DISTRIBUCION
# ============================================================================
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle("Distribucion de Variables de Sensor", fontsize=13, fontweight="bold")

for ax, col in zip(axes.flat, SENSOR_COLS):
    ax.hist(df[col].dropna(), bins=12, color="steelblue", edgecolor="white", alpha=0.85)
    ax.axvline(df[col].mean(),   color="red",    linestyle="--", linewidth=1.2, label="Media")
    ax.axvline(df[col].median(), color="orange",  linestyle=":",  linewidth=1.2, label="Mediana")
    ax.set_title(col)
    ax.set_xlabel("")
    ax.set_ylabel("Frecuencia")
    ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("graficas/02_histogramas.png")
plt.close()
print("-> graficas/02_histogramas.png")


# ============================================================================
# 5. OUTLIERS - BOXPLOTS POR MAQUINA Y GLOBAL
# ============================================================================

# 5a. Boxplot global de sensores
fig, axes = plt.subplots(1, 4, figsize=(14, 5))
fig.suptitle("Boxplots - Valores por Sensor (global)", fontsize=13, fontweight="bold")

for ax, col in zip(axes, SENSOR_COLS):
    ax.boxplot(df[col].dropna(), patch_artist=True,
               boxprops=dict(facecolor="steelblue", color="navy"),
               medianprops=dict(color="red", linewidth=2),
               whiskerprops=dict(color="navy"),
               capprops=dict(color="navy"),
               flierprops=dict(marker="o", color="tomato", markersize=5))
    ax.set_title(col, fontsize=9)
    ax.set_xticks([])

plt.tight_layout()
plt.savefig("graficas/03_boxplot_global.png")
plt.close()
print("-> graficas/03_boxplot_global.png")

# 5b. Boxplot de temperatura por maquina
fig, ax = plt.subplots(figsize=(13, 5))
df.boxplot(column="temperatura_c", by="maquina_id", ax=ax,
           patch_artist=False, grid=True)
ax.set_title("Temperatura por Maquina")
plt.suptitle("")
ax.set_xlabel("Maquina")
ax.set_ylabel("Temperatura (C)")
plt.tight_layout()
plt.savefig("graficas/04_boxplot_temp_maquina.png")
plt.close()
print("-> graficas/04_boxplot_temp_maquina.png")

# 5c. Boxplot de vibracion por estado operativo
fig, ax = plt.subplots(figsize=(8, 5))
df.boxplot(column="vibracion_mm_s", by="estado_operativo", ax=ax, grid=True)
ax.set_title("Vibracion por Estado Operativo")
plt.suptitle("")
ax.set_xlabel("Estado")
ax.set_ylabel("Vibracion (mm/s)")
plt.tight_layout()
plt.savefig("graficas/05_boxplot_vibracion_estado.png")
plt.close()
print("-> graficas/05_boxplot_vibracion_estado.png")


# ============================================================================
# 6. MATRIZ DE CORRELACION
# ============================================================================
print()
corr = df[SENSOR_COLS].corr().round(3)
print("=" * 55)
print("6. MATRIZ DE CORRELACION")
print("=" * 55)
print(corr.to_string())
print()


# ============================================================================
# 7. MAPA DE CALOR (HEATMAP)
# ============================================================================
fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(
    corr,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0,
    square=True,
    linewidths=0.5,
    ax=ax,
    annot_kws={"size": 11}
)
ax.set_title("Mapa de Correlacion - Variables de Sensor", fontsize=12, pad=12)
plt.tight_layout()
plt.savefig("graficas/06_heatmap_correlacion.png")
plt.close()
print("-> graficas/06_heatmap_correlacion.png")


# ============================================================================
# BONUS: Distribucion del estado operativo por maquina (util para reporte)
# ============================================================================
pivot = df.groupby(["maquina_id", "estado_operativo"]).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(12, 5))
pivot.plot(kind="bar", ax=ax, edgecolor="white", colormap="Set2")
ax.set_title("Distribucion de Estado Operativo por Maquina")
ax.set_xlabel("Maquina")
ax.set_ylabel("Cantidad de registros")
ax.legend(title="Estado", bbox_to_anchor=(1.01, 1), loc="upper left")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("graficas/07_estado_por_maquina.png")
plt.close()
print("-> graficas/07_estado_por_maquina.png")


# ============================================================================
# BONUS: Serie temporal de temperatura por maquina
# ============================================================================
maquinas = sorted(df["maquina_id"].unique())
n = len(maquinas)
fig, axes = plt.subplots(4, 3, figsize=(15, 12), sharex=False)
fig.suptitle("Serie Temporal de Temperatura por Maquina", fontsize=13, fontweight="bold")

for ax, maq in zip(axes.flat, maquinas):
    sub = df[df["maquina_id"] == maq].sort_values("fecha_hora")
    ax.plot(sub["fecha_hora"], sub["temperatura_c"], marker="o", markersize=3,
            linewidth=1.5, color="steelblue")
    ax.set_title(maq, fontsize=9)
    ax.tick_params(axis="x", labelsize=6, rotation=20)
    ax.set_ylabel("Temp C", fontsize=7)

# Ocultar ejes sobrantes si los hay
for ax in axes.flat[n:]:
    ax.set_visible(False)

plt.tight_layout()
plt.savefig("graficas/08_serie_temporal_temp.png")
plt.close()
print("-> graficas/08_serie_temporal_temp.png")

print("\nEDA completado. Todas las graficas en la carpeta /graficas/")
