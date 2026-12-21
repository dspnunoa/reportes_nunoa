from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import re

## Aquí va el nombre del archivo a añadir. Se recomienda un nombre breve tipo: infoMESAÑO. Aqui va el nombre sin la extensión (que debe ser siempre csv) ##
new_file = 'infososafe'

## Con la librería pandas creo un dataframe del archivo leído ##
df = pd.read_csv(new_file+'.csv',sep=';',engine='python')

## Cambio el orden
df = df.iloc[::-1].reset_index(drop=True)


## Elimino las filas y columnas vacías ##
# df = df.dropna(axis=0,how='all')
# df = df.dropna(axis=1,how='all')

## Información del nuevo .csv ##
# print(df.shape)
# print(df.columns.tolist())

## "CAMPO NUEVO": "CAMPO ANTIGUO" ##
equivalencias = {
    "ID de Reporte": "ID ASIGNADO /TICKET",
    "Operador": "OPERADOR",
    "Telefono": "TELEFONO RECURRENTE",
    "Descripción del usuario": "DESCRIPCION DEL PROCEDIMIENTO (DETALLES RELEVANTES)",
    "Ubicación": "CALLE",
    "Operador que cerró el reporte": "RADIOPERADOR DE TURNO",
    "Etiquetas": "OBSERVACIONES , DATOS GENERALES , ADICIONALES",
    "Origen": "CANAL DE INGRESO",
    "Tipo (final)": "TIPO DE PROCEDIMIENTO",
    "Subestado: Despacho a procedimiento": "HORA DE ASIGNACION A INSPECTOR",
    "Subestado: Llegada al lugar": "HORA DE ARRIBO",
    "Subestado: Retiro del lugar": "HORA DE TERMINO",
    "Tipo de informador": "TIPO DE RECURRENTE",
    "Guardado como": "ESTADO DEL PROCEDIMIENTO",
}
df["FECHA Y HORA"] = pd.to_datetime(
    df["Fecha del evento"] + " " + df["Hora del evento"],
    format="%d/%m/%Y %H:%M:%S",
    errors="coerce"
)
df["FECHA Y HORA"] = df["FECHA Y HORA"].dt.strftime("%Y-%m-%d %H:%M")
df["CUADRANTE"] = (
    df["Zona"]
    .str.split(",").str[0]
    .str.strip()
    .str.replace("CUADRANTE ", "Nro. ", regex=False)
)

df["COORDENADAS"] = (
    df["Latitud"].astype("string").str.replace(",", ".", regex=False)
    + "," +
    df["Longitud"].astype("string").str.replace(",", ".", regex=False)
).fillna("")
df["NOMBRE DE RECURRENTE"] = (
    df["Nombre"].astype("string").fillna("") + " " +
    df["Apellido"].astype("string").fillna("")
)
# df["INFORME"] = (
#     df["Notas del reporte"].astype("string").fillna("") + " | " + df["Información adicional"].astype("string").fillna("")
# )
notas = df["Notas del reporte"].astype("string").fillna("").str.strip()

adicional = df["Información adicional"].astype("string").fillna("").str.strip()

df["INFORME"] = (
    notas
    + (" | " + adicional).where((notas != "") & (adicional != ""), adicional)
)
df["NRO"] = range(1, len(df) + 1)
df = df.rename(columns=equivalencias)

df = df.drop(columns=["ID Usuario", "Fecha y hora de creación", "Fecha y hora atención", "Fecha y hora de cierre", "Fecha de atención", "Hora de atención", "Fecha de cierre", "Hora de cierre", "Vehículo encargado por robo", "Notas del reporte", "Información adicional", "Ver detalle","Latitud", "Correo", "Categoría","Nombre", "Apellido", "Turnos", "Eliminado por", "Fecha y hora de eliminación","Tipo (inicial)","Seguidores", "Equipos","Longitud","Mapa de localización", "Correo del operador", "Calificación", "Mensaje de cierre", "Fecha del evento", "Hora del evento", "Zona", "Repetido"], errors="ignore")



## Orden campos ##
#df = df[['NRO','ID ASIGNADO /TICKET','FECHA Y HORA','OPERADOR','CANAL DE INGRESO','TIPO DE RECURRENTE','NOMBRE DE RECURRENTE','TELEFONO RECURRENTE','DESCRIPCION DEL PROCEDIMIENTO (DETALLES RELEVANTES)','TIPO DE PROCEDIMIENTO','CALLE','CUADRANTE','RADIOPERADOR DE TURNO','ESTADO DEL PROCEDIMIENTO','HORA DE ASIGNACION A INSPECTOR','HORA DE ARRIBO','HORA DE TERMINO','INFORME',"OBSERVACIONES , DATOS GENERALES , ADICIONALES",'COORDENADAS']]

## Creo campos faltantes ## 
campos_final = ['NRO','ID ASIGNADO /TICKET','FECHA Y HORA','OPERADOR','CANAL DE INGRESO','TIPO DE RECURRENTE','AREA O SECCIÓN DEL RECURRENTE','NOMBRE DE RECURRENTE','TELEFONO RECURRENTE','DESCRIPCION DEL PROCEDIMIENTO (DETALLES RELEVANTES)','CATEGORIA','TIPO DE PROCEDIMIENTO','CALLE','NUMERACIÓN','CALLE QUE INTERSECTA','LUGAR PÚBLICO /  PRIVADO','ACLARATORIA DE LA UBICACIÓN','CUADRANTE','RADIOPERADOR DE TURNO','NRO DE MOVIL','INSPECTOR ASIGNADO AL PROCEDIMIENTO','ESTADO DEL PROCEDIMIENTO','HORA DE ASIGNACION A INSPECTOR','HORA DE ARRIBO','HORA DE TERMINO','INFORME','FINALIZACIÓN','APOYO/ASISTENCIA','COMISARIA','SEREMI','DERIVACIÓN A OTRA COMUNA',"OBSERVACIONES , DATOS GENERALES , ADICIONALES",'CONNOTACIÓN','COORDENADAS']
campos = list(df.columns)
for element in campos_final:
    if element not in campos:
        df[element] = ""
df = df[['NRO','ID ASIGNADO /TICKET','FECHA Y HORA','OPERADOR','CANAL DE INGRESO','TIPO DE RECURRENTE','AREA O SECCIÓN DEL RECURRENTE','NOMBRE DE RECURRENTE','TELEFONO RECURRENTE','DESCRIPCION DEL PROCEDIMIENTO (DETALLES RELEVANTES)','CATEGORIA','TIPO DE PROCEDIMIENTO','CALLE','NUMERACIÓN','CALLE QUE INTERSECTA','LUGAR PÚBLICO /  PRIVADO','ACLARATORIA DE LA UBICACIÓN','CUADRANTE','RADIOPERADOR DE TURNO','NRO DE MOVIL','INSPECTOR ASIGNADO AL PROCEDIMIENTO','ESTADO DEL PROCEDIMIENTO','HORA DE ASIGNACION A INSPECTOR','HORA DE ARRIBO','HORA DE TERMINO','INFORME','FINALIZACIÓN','APOYO/ASISTENCIA','COMISARIA','SEREMI','DERIVACIÓN A OTRA COMUNA',"OBSERVACIONES , DATOS GENERALES , ADICIONALES",'CONNOTACIÓN','COORDENADAS']]
df["CALLE QUE INTERSECTA"] = df["CALLE QUE INTERSECTA"].astype("string").fillna("")

# print(df.shape)
# print(df.columns.tolist())


## Funciones ##
## Función que verifique cuadrantes
def fcuadrante(valor):
    if valor not in ['Nro. 131', 'Nro. 120', 'Nro. 118', 'Nro. 132', 'Nro. 130', 'Nro. 121', 'Nro. 119', 'Nro. 133', 'Nro. 129']:
        return 'No aplica'
    return valor
df['CUADRANTE'] = df['CUADRANTE'].apply(fcuadrante)
## Función que vea origen
def fcanalingreso(valor):
    if valor == 'Aplicación SOSAFE':
        return 'SOSAFE'
    elif valor == 'Radio':
        return 'INTERNO'
    elif valor == 'Interno':
        return 'INTERNO'
    elif valor == 'Whatsapp':
        return 'INTERNO'
    elif valor == 'Carabineros':
        return 'EXTERNO'
    elif valor == 'Terreno':
        return 'INTERNO'
    return valor
df['CANAL DE INGRESO'] = df['CANAL DE INGRESO'].apply(fcanalingreso)
## Función estado
def festado(valor):
    if valor == 'Resuelto':
        return 'FINALIZADO'
    elif valor == 'Pendiente':
        return 'PENDIENTE'
    return valor
df['ESTADO DEL PROCEDIMIENTO'] = df['ESTADO DEL PROCEDIMIENTO'].apply(festado)
## Función tipos
def ftipo(valor):
    if valor == 'Basura o Micro basural':
        return 'Botar chicle, colillas o desechos en la vía pública'
    elif valor == 'Campamento o Ruco':
        return 'Carpa o Ruco en BNUP'
    elif valor == 'Consumo de alcohol':
        return 'Consumo de alcohol en vía pública'
    elif valor == 'Drogas':
        return 'Consumo de drogas'
    elif valor == 'Micro basural':
        return 'Microbasural'
    elif valor == 'Situación de calle':
        return 'Persona situación de calle'
    elif valor == 'Accidente':
        return 'Accidente de tránsito (choque/colisión/atropello)'
    elif valor == 'Vereda en mal estado':
        return 'Acera en mal estado'
    elif valor == 'Alcantarillado colapsado':
        return 'Alcantarilla colapsada'
    elif valor == 'Inundaciones':
        return 'Anegamiento de calle y paso bajo nivel'
    elif valor == 'Emergencia de Ambulancia':
        return 'Emergencia de salud'
    elif valor == 'Cable en la vía':
        return 'Cables a baja altura / Cables cortados'
    elif valor == 'Árbol caído':
        return 'Caida de arbol'
    elif valor == 'Alumbrado público':
        return 'Circuito y luminarias dañadas'
    elif valor == 'Corte de luz':
        return 'Corte energía eléctrica'
    elif valor == 'Corte de agua':
        return 'Corte suministro de agua potable'
    elif valor == 'Fuga de gas o Derrame peligroso':
        return 'Emanación de gas/ Derrame o Materiales peligrosos'
    elif valor == 'Fuga de gas':
        return 'Emanación de gas/ Derrame o Materiales peligrosos'
    elif valor == 'Fuga de agua':
        return 'Filtración agua potable'
    elif valor == 'Incendio o Emergencia de Bomberos':
        return 'Incendio o amago'
    elif valor == 'Incendio':
        return 'Incendio o amago'
    elif valor == 'Mascota perdida':
        return 'Mascota atrapada/perdida'
    elif valor == 'Pavimento dañado':
        return 'Pavimento en mal estado'
    elif valor == 'Poste caído':
        return 'Postes dañados'
    elif valor == 'Señalética en mal estado':
        return 'Señalética o elemento caida'
    elif valor == 'Alcantarilla sin tapa':
        return 'Tapa de servicios'
    elif valor == 'Accidente, Emergencia de Seguridad, Emergencia de Ambulancia o Emergencia de Bomberos':
        return 'Apoyo a Bomberos'
    elif valor == 'Comercio ambulante':
        return 'Comercio ambulante Ilegal'
    elif valor == 'Vehículo mal estacionado':
        return 'Vehiculo MAL Estacionado'
    elif valor == 'Vehículo sospechoso':
        return 'Vehículo sospechoso'
    elif valor == 'Ruidos molestos':
        return 'Fiscalizacion Ruidos Molestos'
    elif valor == 'Graffiti':
        return 'Realizacion de Graffitis / Pintar sin autorización'
    elif valor == 'Disturbios':
        return 'Disturbios'
    elif valor == 'Acoso sexual':
        return 'Delito sexual'
    elif valor == 'Disturbios, Robo a persona o Robo de vehículo':
        return 'Detención ciudadana'
    elif valor == 'Disparos arma de fuego':
        return 'Disparos'
    elif valor == 'Emergencia de Seguridad o Violencia intrafamiliar':
        return 'VIF'
    elif valor == 'Robo':
        return 'Hurto'
    elif valor == 'Persona extraviada':
        return 'Persona extraviada / desorientada'
    elif valor == 'Actividad sospechosa o Robo a casa':
        return 'Posible sospechoso al interior'
    elif valor == 'Robo a persona':
        return 'Robo con violencia'
    elif valor == 'Robo de vehículo':
        return 'Robo de vehículo en BNUP'
    elif valor == 'Robo a casa':
        return 'Robo en lugar habitado'
    elif valor == 'Violencia intrafamiliar':
        return 'VIF'
    elif valor == 'Persona en situación de riesgo o Violencia intrafamiliar':
        return 'Vulneración NNA'
    elif valor == 'Prueba':
        return 'Otros'
    elif valor == 'Maltrato Animal':
        return 'Maltrato animal'
    elif valor == 'Basura':
        return 'Microbasural'
    elif valor == 'Emergencia de Bomberos':
        return 'Incendio o amago'
    elif valor == 'Emergencia de Seguridad':
        return 'Actividad sospechosa'
    elif valor == 'Robo de cables':
        return 'Hurto'
    elif valor == 'Persona en situación de riesgo':
        return 'Actividad sospechosa'
    elif valor == 'Derrame peligroso':
        return 'Emanación de gas/ Derrame o Materiales peligrosos'
    elif valor == 'Motochorros':
        return 'Motochorros '
    return valor
df['TIPO DE PROCEDIMIENTO'] = df['TIPO DE PROCEDIMIENTO'].apply(ftipo)
## Función categoría
def fcategoria(valor):
    if valor in ['Actividad sospechosa','Agresión','Alarma activada','Amenazas','Artefacto explosivo o paquete sospechoso','Daños propiedad privada','Daños propiedad pública','Delito sexual','Detención ciudadana','Detenidos','Disparos','Disturbios','Fuegos artificiales','Homicidio','Homicidio Frustrado','Hurto','Maltrato animal','Marchas/manifestaciones','Persona extraviada / desorientada','Posible sospechoso al interior','Riña','Robo con intimidación','Robo con violencia','Robo de especies de o desde vehículo','Robo de vehículo en BNUP','Robo en BNUP','Robo en lugar habitado','Robo en lugar no habitado','Robo frustrado','Robo por sorpresa','Toma establecimiento educacional','Trafico Drogas','Vehículo con encargo','Vehiculo sospechoso','Incumplimiento medida cautelar','VIF','Vulneración derechos adultos mayores','Vulneración NNA','Motochorros ','Apoyo a Carabineros','Servicio DRONE']:
        return 'Seguridad'
    elif valor in ['7X3 delitos violentos','Control de Transito','Operativo Conjunto a otras Municipalidades','Operativo Conjunto Carabineros','Operativo conjunto Delegación Presidencial','Operativo conjunto Dirección de Inspección','Operativo MTT','Operativo otras direcciones Municilapales','Operativo Seremi Salud','Operativos Conjunto PDI','P.V.P','Patrulla Mixta','Patrullaje focalizado Carabineros','Patrullaje focalizado Preventivo','Patrullaje preventivo general','Punto fijo','Ruta calle','Servicio especial Colegios','Servicio Estadio','Servicio FEI','Servicio turístico Plaza Ñuñoa-Barrio Italia','Vigilancia especial']:
        return 'Planes Operativos'
    elif valor in ['Comercio ambulante Ilegal','Fiscalización alcoholes','Fiscalización aparcadores ilegales','Fiscalización de tránsito','Vehiculo MAL Estacionado','Vehículo sospechoso','Fiscalización ingesta de alcohol en vía pública','Fiscalizacion Retiro de circulación de vehiculo motorizado','Fiscalizacion Ruidos Molestos','Fiscalizaciones (BNUP, comercio, etc)','Trabajos fuera de horario','Vehículo abandonado','Realizacion de Graffitis / Pintar sin autorización']:
        return 'Fiscalización'
    elif valor in ['Botar chicle, colillas o desechos en la vía pública','Carpa o Ruco en BNUP','Consumo de alcohol en vía pública','Consumo de drogas','Ebriedad','Microbasural','Persona situación de calle']:
        return 'Incivilidades'
    elif valor in ['Accidente de tránsito (choque/colisión/atropello)','Acera en mal estado','Alcantarilla colapsada','Anegamiento de calle y paso bajo nivel','Anegamiento domicilios','Suicidio/Intento','Cables a baja altura / Cables cortados','Caida de arbol','Circuito y luminarias dañadas','Corte energía eléctrica','Corte suministro de agua potable','Desganche arbolado','Emanación de gas/ Derrame o Materiales peligrosos','Emergencia de salud','Filtración agua potable','Incendio o amago','Mascota atrapada/perdida','Pavimento en mal estado','Postes dañados','Semáforo defectuoso','Señalética o elemento caida','Tapa de servicios','Otra contingencia BNUP','Apoyo a Bomberos','Apoyo a SAMU']:
        return 'Emergencia/Espacio Públicos'
    elif valor == 'Otros':
        return 'Otros'
    return valor
df['CATEGORIA'] = df['TIPO DE PROCEDIMIENTO'].apply(fcategoria)
## Función horas de 1,2,3
df["HORA DE ASIGNACION A INSPECTOR"] = pd.to_datetime(
    df["HORA DE ASIGNACION A INSPECTOR"],
    format="%Y-%m-%d %H:%M:%S",
    errors="coerce"
).dt.strftime("%H:%M").fillna("")
df["HORA DE ARRIBO"] = pd.to_datetime(
    df["HORA DE ARRIBO"],
    format="%Y-%m-%d %H:%M:%S",
    errors="coerce"
).dt.strftime("%H:%M").fillna("")
df["HORA DE TERMINO"] = pd.to_datetime(
    df["HORA DE TERMINO"],
    format="%Y-%m-%d %H:%M:%S",
    errors="coerce"
).dt.strftime("%H:%M").fillna("")
## Función calles
def separar_direccion(direccion):

    if pd.isna(direccion):
        return "", ""

    # Eliminar información posterior a la primera coma
    direccion = str(direccion).split(",")[0]

    # Normalizar espacios y guiones
    direccion = re.sub(r"\s+", " ", direccion).strip()
    direccion = re.sub(r"[–—]", "-", direccion)

    # Identificar intersecciones
    if re.search(r"&|\besquina\b", direccion, re.IGNORECASE):
        return direccion, ""

    # Proteger nombres de calles numeradas
    if re.fullmatch(
        r"(pasaje|pje\.?|peatones|peatonal|calle)\s+\d+",
        direccion,
        re.IGNORECASE
    ):
        return direccion, ""

    # Buscar numeración simple, rangos o S/N
    coincidencia = re.search(
        r"\s+(\d+(?:\s*-\s*\d+)?(?:[A-Za-z]|\s+[A-Za-z])?|S/N)$",
        direccion,
        re.IGNORECASE
    )

    if coincidencia:
        calle = direccion[:coincidencia.start()].strip()
        numeracion = coincidencia.group(1)

        # Normalizar espacios en rangos
        numeracion = re.sub(r"\s*-\s*", "-", numeracion)

        return calle, numeracion

    return direccion, ""
df[["CALLE", "NUMERACIÓN"]] = (
    df["CALLE"]
    .apply(separar_direccion)
    .apply(pd.Series)
)
df["CALLE"] = df["CALLE"].astype("string").fillna("")

## Imprimo los elementos diferentes que hay en un campo en especifico (para corregir errores) ##
lfinal = ['7X3 delitos violentos', 'Accidente de tránsito (choque/colisión/atropello)', 'Acera en mal estado', 'Actividad sospechosa', 'Agresión', 'Alarma activada', 'Alcantarilla colapsada', 'Amenazas', 'Anegamiento de calle y paso bajo nivel', 'Anegamiento domicilios', 'Apoyo a Bomberos', 'Apoyo a Carabineros', 'Apoyo a SAMU', 'Artefacto explosivo o paquete sospechoso', 'Botar chicle, colillas o desechos en la vía pública', 'Cables a baja altura / Cables cortados', 'Caida de arbol', 'Carpa o Ruco en BNUP', 'Circuito y luminarias dañadas', 'Comercio ambulante Ilegal', 'Consumo de alcohol en vía pública', 'Consumo de drogas', 'Control de Transito', 'Corte energía eléctrica', 'Corte suministro de agua potable', 'Daños propiedad privada', 'Daños propiedad pública', 'Delito sexual', 'Desganche arbolado', 'Detención ciudadana', 'Detenidos', 'Disparos', 'Disturbios', 'Ebriedad', 'Emanación de gas/ Derrame o Materiales peligrosos', 
'Emergencia de salud', 'Filtración agua potable', 'Fiscalizacion Retiro de circulación de vehiculo motorizado', 'Fiscalizacion Ruidos Molestos', 'Fiscalizaciones (BNUP, comercio, etc)', 'Fiscalización alcoholes', 'Fiscalización aparcadores ilegales', 'Fiscalización de tránsito', 'Fiscalización ingesta de alcohol en vía pública', 'Fuegos artificiales', 'Homicidio', 'Homicidio Frustrado', 'Hurto', 
'Incendio o amago', 'Incumplimiento medida cautelar', 'Labores administrativas', 'Maltrato animal', 'Marchas/manifestaciones', 'Mascota atrapada/perdida', 'Microbasural', 'Motochorros ', 'Novedades Central', 'Operativo Conjunto Carabineros', 'Operativo Conjunto a otras Municipalidades', 'Operativo MTT', 'Operativo Seremi Salud', 'Operativo conjunto Delegación Presidencial', 'Operativo conjunto Dirección de Inspección', 'Operativo otras direcciones Municilapales', 'Operativos Conjunto PDI', 'Otra contingencia BNUP', 'Otros', 'P.V.P', 'Patrulla Mixta', 'Patrullaje focalizado Carabineros', 'Patrullaje focalizado Preventivo', 'Patrullaje preventivo general', 'Pavimento en mal estado', 'Persona extraviada / desorientada', 'Persona situación de calle', 'Posible Fallecido/Emergencia de Salud', 
'Posible sospechoso al interior', 'Postes dañados', 'Punto fijo', 'Riña', 'Robo con intimidación', 'Robo con violencia', 'Robo de especies de o desde vehículo', 'Robo de vehículo en BNUP', 'Robo en BNUP', 'Robo en lugar habitado', 'Robo en lugar no habitado', 'Robo frustrado', 'Robo por sorpresa', 'Ruta calle', 'Semáforo defectuoso', 'Servicio Estadio', 'Servicio FEI', 'Servicio especial Colegios', 'Servicio turístico Plaza Ñuñoa-Barrio Italia', 'Señalética o elemento caida', 'Suicidio/Intento', 'Tapa de servicios', 'Toma establecimiento educacional', 'Trabajos fuera de horario', 'Trafico Drogas', 'Traslado de documentos o funcionarios/limpieza de móvil', 'VIF', 'Vehiculo MAL Estacionado', 'Vehiculo sospechoso', 'Vehículo abandonado', 'Vehículo con encargo', 'Vehículo sospechoso', 'Vigilancia especial', 'Vulneración NNA', 'Vulneración derechos adultos mayores', 'Realizacion de Graffitis / Pintar sin autorización', 'Servicio DRONE', 'nan']
lprod = list(df['TIPO DE PROCEDIMIENTO'].unique())
## Chequeo tipos de procedimientos mal ingresados ##
print('---')
print('PROCEDIMIENTOS MAL ENCONTRADOS')
for element in lprod:
    if element not in lfinal:
        print(str(element)+'.')
print('---')

## Correr esto para un chequeo exhaustivo ##
# print('XXXX ENCONTRADOS:')
# print(list(df['TIPO DE PROCEDIMIENTO'].unique()))
# calles = df[["CALLE","NUMERACIÓN"]]
# calles.to_csv("fixcalles.csv", index=False, sep=';')
## Guardo y creo nuevo .csv ##
#print(df.dtypes)
df.to_csv('infoaddP.csv', index=False,sep=';')