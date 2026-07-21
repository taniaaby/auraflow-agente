import os
import pandas as pd
from pypdf import PdfReader

CARPETA = "documentos"

print("=== Archivos encontrados ===")
for archivo in os.listdir(CARPETA):
    print("-", archivo)

print("\n=== Probando lectura de PDFs ===")
for archivo in os.listdir(CARPETA):
    if archivo.endswith(".pdf"):
        ruta = os.path.join(CARPETA, archivo)
        reader = PdfReader(ruta)
        texto = reader.pages[0].extract_text()
        print(f"\n📄 {archivo} -> {len(reader.pages)} página(s)")
        print("Primeras 100 letras:", texto[:100].replace("\n", " "))

print("\n=== Probando lectura de CSV ===")
for archivo in os.listdir(CARPETA):
    if archivo.endswith(".csv"):
        ruta = os.path.join(CARPETA, archivo)
        df = pd.read_csv(ruta)
        print(f"\n📊 {archivo} -> {df.shape[0]} filas, {df.shape[1]} columnas")
        print(df.head())