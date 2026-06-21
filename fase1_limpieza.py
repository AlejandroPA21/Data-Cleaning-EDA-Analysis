import re
import numpy as np
import pandas as pd

RAW_PATH    = "Production_RawDataSet (1).csv"
CLEAN_PATH  = "sensores_limpios.csv"

df = pd.read_csv(
    RAW_PATH,
    sep=";",
    na_values=["null", "NULL", "N/A", "n/a", "", " "],
    dtype=str,
)

original_shape = df.shape
print(f"[CARGA]  Dataset crudo: {original_shape[0]} filas x {original_shape[1]} columnas")
print(f"[CARGA]  Columnas: {df.columns.tolist()}\n")

SENSOR_COLS = ["temperatura_c", "presion_psi", "vibracion_mm_s", "potencia_kw"]

PHYSICAL_BOUNDS = {
    "temperatura_c"  : (0.0,   200.0),
    "presion_psi"    : (0.0,   300.0),
    "vibracion_mm_s" : (0.0,    50.0),
    "potencia_kw"    : (0.1,   500.0),
}

df[SENSOR_COLS] = df[SENSOR_COLS].apply(pd.to_numeric, errors="coerce")

for col, (lo, hi) in PHYSICAL_BOUNDS.items():
    mask_out = ~df[col].between(lo, hi, inclusive="both")
    n_flagged = mask_out.sum()
    df.loc[mask_out, col] = np.nan
    if n_flagged:
        print(f"[P1/P2/P9] {col}: {n_flagged} valor(es) fuera de rango físico -> NaN")

def flag_iqr_outliers(series: pd.Series, factor: float = 3.0) -> pd.Series:
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return series
    lower, upper = q1 - factor * iqr, q3 + factor * iqr
    return series.where(series.between(lower, upper))

for col in SENSOR_COLS:
    df[col] = df.groupby("maquina_id")[col].transform(flag_iqr_outliers)

print()

df[SENSOR_COLS] = (
    df.groupby("maquina_id")[SENSOR_COLS]
    .transform(lambda g: g.interpolate(method="linear", limit_direction="both"))
)

nulos_sensor = df[SENSOR_COLS].isna().sum().sum()
print(f"[P3]  NaN restantes en sensores tras interpolación: {nulos_sensor}")

n_maq_nulos = df["maquina_id"].isna().sum()
df["maquina_id"] = df["maquina_id"].ffill()
print(f"[P3]  maquina_id: {n_maq_nulos} nulo(s) imputado(s) con ffill")

n_tec_nulos = df["tecnico_responsable"].isna().sum()
df["tecnico_responsable"] = df["tecnico_responsable"].fillna("DESCONOCIDO")
print(f"[P3]  tecnico_responsable: {n_tec_nulos} nulo(s) -> 'DESCONOCIDO'")

n_lote_nulos = df["lote_produccion"].isna().sum()
df["lote_produccion"] = df["lote_produccion"].ffill()
print(f"[P3]  lote_produccion: {n_lote_nulos} nulo(s) imputado(s) con ffill\n")

df = df.drop(columns=["time stamp"], errors="ignore")
print("[P5]  Columna 'time stamp' eliminada (redundante y con timestamps inválidos)")

df["fecha_hora"] = pd.to_datetime(df["fecha_hora"], dayfirst=True, errors="coerce")

n_fechas_invalidas = df["fecha_hora"].isna().sum()
print(f"[P4]  Fechas imposibles detectadas: {n_fechas_invalidas}")

if n_fechas_invalidas > 0:
    df["fecha_hora"] = (
        df["fecha_hora"]
        .astype("int64")
        .replace(-9223372036854775808, np.nan)
        .interpolate(method="linear")
        .astype("int64")
        .pipe(pd.to_datetime, unit="ns")
    )
    print(f"[P4]  {n_fechas_invalidas} fecha(s) imposible(s) interpolada(s) linealmente")

df = df.sort_values(["maquina_id", "fecha_hora"]).reset_index(drop=True)
print(f"[P4]  Dataset ordenado por (maquina_id, fecha_hora)\n")

pattern_maquina = r"(M\d{2})"
n_antes = df["maquina_id"].nunique()
df["maquina_id"] = (
    df["maquina_id"]
    .str.extract(pattern_maquina, expand=False)
    .fillna(df["maquina_id"])
)
n_despues = df["maquina_id"].nunique()
print(f"[P6]  maquina_id: {n_antes} valor(es) únicos -> {n_despues} tras normalización regex")
print(f"[P6]  IDs únicos: {sorted(df['maquina_id'].unique())}\n")

antes_lotes = df["lote_produccion"].value_counts().to_dict()

lote_upper = df["lote_produccion"].str.strip().str.upper()
numeros = lote_upper.str.extract(r"LOT[^A-Z0-9]*(\d+)", expand=False)
df["lote_produccion"] = "LOT-" + numeros.fillna(lote_upper)

despues_lotes = df["lote_produccion"].value_counts().to_dict()
print(f"[P7]  lote_produccion antes: {sorted(set(antes_lotes))}")
print(f"[P7]  lote_produccion después: {sorted(set(despues_lotes))}\n")

mask_un_char_rep = df["tecnico_responsable"].apply(
    lambda x: isinstance(x, str) and len(x) > 1 and len(set(x)) == 1
)
mask_sin_letras = ~df["tecnico_responsable"].str.contains(r"[a-zA-ZáéíóúÁÉÍÓÚñÑ]", na=False)
mask_corrupto   = mask_un_char_rep | mask_sin_letras

n_corruptos = mask_corrupto.sum()
df.loc[mask_corrupto, "tecnico_responsable"] = np.nan
df["tecnico_responsable"] = df["tecnico_responsable"].ffill().fillna("DESCONOCIDO")
print(f"[P8]  tecnico_responsable: {n_corruptos} valor(es) corrupto(s) -> imputado con ffill\n")

INSP_MAP = {
    "auto"   : "AUTOMATICO",
    "inspect": "INSPECCION_MANUAL",
    "demand" : "BAJO_DEMANDA",
}
antes_insp = df["inspectedby"].value_counts().to_dict()
df["inspectedby"] = (
    df["inspectedby"]
    .str.strip()
    .str.lower()
    .map(INSP_MAP)
    .fillna("DESCONOCIDO")
)
print(f"[P10] inspectedby antes: {antes_insp}")
print(f"[P10] inspectedby después: {df['inspectedby'].value_counts().to_dict()}\n")

df["id_sensor"]          = df["id_sensor"].astype("int64")
df["maquina_id"]         = df["maquina_id"].astype("category")
df["estado_operativo"]   = df["estado_operativo"].str.strip().astype("category")
df["inspectedby"]        = df["inspectedby"].astype("category")
df["tecnico_responsable"]= df["tecnico_responsable"].astype("category")
df["lote_produccion"]    = df["lote_produccion"].astype("category")

print(f"[TIPOS] Dtypes finales:\n{df.dtypes}\n")

df["_fecha_redondeada"] = df["fecha_hora"].dt.round("5min")
n_antes_dup = len(df)
df = df.drop_duplicates(subset=["maquina_id", "_fecha_redondeada"], keep="first")
df = df.drop(columns=["_fecha_redondeada"])
n_eliminados_dup = n_antes_dup - len(df)
print(f"[DUP]  Duplicados semánticos eliminados: {n_eliminados_dup}")

print("\n" + "="*60)
print("REPORTE DE CALIDAD POST-LIMPIEZA")
print("="*60)
print(f"  Shape original  : {original_shape}")
print(f"  Shape limpio    : {df.shape}")
print(f"  NaN restantes   :\n{df.isna().sum()}")
print(f"\n  Estadísticas descriptivas sensores:")
print(df[SENSOR_COLS].describe().round(3))
print(f"\n  Distribución estado_operativo:")
print(df["estado_operativo"].value_counts())
print("="*60)

df.to_csv(CLEAN_PATH, index=False, encoding="utf-8-sig", sep=",")
print(f"\nDataset limpio exportado -> '{CLEAN_PATH}'")
print(f"    {df.shape[0]} filas × {df.shape[1]} columnas")
