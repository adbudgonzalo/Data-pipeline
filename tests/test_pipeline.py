import pytest
import pandas as pd

def test_ventas_schema_validation():
    """Valida que el DataFrame contenga las columnas obligatorias para el modelo de ventas."""
    data = {
        'id_venta': [1, 2],
        'monto': [150.50, 200.00],
        'fecha': ['2026-01-01', '2026-01-02']
    }
    df = pd.DataFrame(data)
    
    assert 'id_venta' in df.columns
    assert 'monto' in df.columns
    assert df['id_venta'].isnull().sum() == 0
    assert (df['monto'] > 0).all()