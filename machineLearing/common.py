from pathlib import Path
import pandas as pd

ml_dir = Path(__file__).resolve().parent
Root = ml_dir.parent
Data_dir = Root/"data"/"hemomw_mock_data"
reports = ml_dir/"reports"
models = ml_dir/"models"
SEED = 2026

def read(name: str, **kwargs):
    return pd.read_csv(Data_dir/f"{name}.csv",encoding="utf-8-sig",**kwargs)
