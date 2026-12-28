import pandas as pd

columna_fecha = "FECHA Y HORA"          # Cambia por el nombre real de la columna de fecha
columna_cuadrante = "CATEGORIA"

df_filtro = pd.read_csv("filt.csv",sep=';',engine='python')
df_completo = pd.read_csv("info.csv",sep=';',engine='python')

# 1. Normalizar fechas
fechas_filtro = pd.to_datetime(
    df_filtro[columna_fecha].astype(str).str.strip(),
    format="%Y-%m-%d %H:%M:%S",
    errors="coerce",
)

fechas_completas = pd.to_datetime(
    df_completo[columna_fecha].astype(str).str.strip(),
    format="%Y-%m-%d %H:%M",
    errors="coerce",
)

# 2. Filtrar coincidencias
claves_validas = set(fechas_filtro.dropna())
mascara = fechas_completas.isin(claves_validas)

resultado = df_completo[mascara].copy()
resultado["_fecha_clave"] = fechas_completas[mascara]

# 3. Prioridad: 0 para 'Nro. 129', 1 para cualquier otro valor
cuadrante_limpio = resultado[columna_cuadrante].astype(str).str.strip()
resultado["_prioridad_cuadrante"] = (cuadrante_limpio != "Fiscalización").astype(int)

# 4. Ordenar y quedarnos con una fila por fecha
resultado = (
    resultado.sort_values(by=["_fecha_clave", "_prioridad_cuadrante"])
    .drop_duplicates(subset=["_fecha_clave"], keep="first")
)

# 5. Dejar la fecha lista para Excel y limpiar columnas auxiliares
resultado[columna_fecha] = resultado["_fecha_clave"]
resultado = resultado.drop(columns=["_fecha_clave", "_prioridad_cuadrante"])

resultado.to_excel("archivo3.xlsx", index=False)