import os
import pandas as pd

hojas = pd.read_excel("formularioSOSAFE.xlsx", sheet_name=None)
# print(list(hojas.keys()))
for nombre, df in hojas.items():
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.upper()
    )


# Exporto todas las hojas del archivo "hojas" .xlsx a archivos .csv
# os.makedirs("csv_exportados", exist_ok=True)
# for nombre, df in hojas.items():
#     df.to_csv(
#         f"csv_exportados/{nombre}.csv",
#         sep=";",
#         index=False,
#         encoding="utf-8-sig"
#     )
#     print(f"Exportado: {nombre}.csv")

## Desglose por hoja
# for nombre, df in hojas.items():
#     print(f"\nHOJA: {nombre}")
#     print(f"Registros: {len(df)}")
#     print(f"Cantidad de columnas: {len(df.columns)}")
#     print(f"Columnas: {df.columns.tolist()}")

df_resumen = pd.DataFrame([
    {
        "HOJA": nombre,
        "REGISTROS": len(df),
        "CANTIDAD COLUMNAS": len(df.columns)
    }
    for nombre, df in hojas.items()
])

#print(df_resumen)

columnas_comunes = set.intersection(
    *[set(df.columns) for df in hojas.values()]
)

primera_hoja = next(iter(hojas.values()))

columnas_comunes = [
    columna for columna in primera_hoja.columns
    if columna in columnas_comunes
]

print(columnas_comunes)

def generar_informacion_adicional(fila):

    elementos = []

    for campo, valor in fila.items():

        if pd.notna(valor) and str(valor).strip() != "":
            elementos.append(
                f"{campo}: {str(valor).strip()}."
            )

    return " ".join(elementos)

hojas_normalizadas = {}

for nombre, df in hojas.items():

    # Identificar las columnas específicas de la hoja
    columnas_extra = [
        columna for columna in df.columns
        if columna not in columnas_comunes
    ]

    # Conservar las columnas comunes
    df_normalizado = df[columnas_comunes].copy()

    # Consolidar los campos adicionales
    if columnas_extra:
        df_normalizado["INFORMACIÓN ADICIONAL"] = (
            df[columnas_extra]
            .apply(generar_informacion_adicional, axis=1)
        )
    else:
        df_normalizado["INFORMACIÓN ADICIONAL"] = ""

    # Identificar la hoja de origen
    #df_normalizado["HOJA ORIGEN"] = nombre

    # Guardar el DataFrame normalizado
    hojas_normalizadas[nombre] = df_normalizado
df_final = pd.concat(
    hojas_normalizadas.values(),
    ignore_index=True
)
df_final.to_csv(
    "consolidado.csv",
    sep=";",
    index=False,
    encoding="utf-8-sig"
)
todas_columnas = set.union(
    *[set(df.columns) for df in hojas.values()]
)

print(sorted(todas_columnas))
df_comparacion = pd.DataFrame({
    nombre: [
        columna in df.columns
        for columna in sorted(todas_columnas)
    ]
    for nombre, df in hojas.items()
}, index=sorted(todas_columnas))

df_comparacion.index.name = "CAMPO"

print(df_comparacion)