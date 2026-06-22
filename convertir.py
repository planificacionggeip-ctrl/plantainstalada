import pandas as pd

# Leemos el CSV original con tu separador
df = pd.read_csv('plantaInstalada.csv', sep=';', low_memory=False)

# Lo guardamos en formato Parquet (se comprimirá automáticamente)
df.to_parquet('modelo.parquet', index=False)
print("¡Conversión completada! Ahora tienes un archivo llamado modelo.parquet")