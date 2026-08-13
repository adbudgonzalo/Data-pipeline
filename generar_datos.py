import pandas as pd
import numpy as np
import os

# Asegurarse de que el directorio existe
os.makedirs('data/raw', exist_ok=True)

num_rows = 2000
productos = ['Laptop', 'Mouse', 'Teclado', 'Monitor', 'Auriculares', 'Silla Ergonomica', 'Cable HDMI', 'Webcam']

# Semilla para que los datos sean reproducibles
np.random.seed(42)

# Generación de las 4 columnas exactas requeridas
data = {
    'id_venta': np.arange(1, num_rows + 1, dtype=int),
    'producto': np.random.choice(productos, size=num_rows),
    'cantidad': np.random.randint(1, 15, size=num_rows, dtype=int),
    'precio_unitario': np.round(np.random.uniform(15.0, 2500.0, size=num_rows), 2),
}

df = pd.DataFrame(data)

# Sobrescribir el archivo parquet actual
output_path = 'data/raw/ventas.parquet'
df.to_parquet(output_path, index=False)

print(f"Dataset generado exitosamente: {len(df)} filas en {output_path}")
print("Columnas:", df.columns.tolist())
print(df.head())
print(df['precio_unitario'].describe())

