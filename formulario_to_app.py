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


## Exporto todas las hojas del archivo "hojas" .xlsx a archivos .csv
# os.makedirs("csv_exportados", exist_ok=True)
# for nombre, df in hojas.items():
#     df.to_csv(
#         f"csv_exportados/{nombre}.csv",
#         sep=";",
#         index=False,
#         encoding="utf-8-sig"
#     )

#     print(f"Exportado: {nombre}.csv")
for nombre, df in hojas.items():
    print(f"\nHOJA: {nombre}")
    print(f"Registros: {len(df)}")
    print(f"Cantidad de columnas: {len(df.columns)}")
    print(f"Columnas: {df.columns.tolist()}")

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

print(sorted(columnas_comunes))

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