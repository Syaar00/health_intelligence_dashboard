from pathlib import Path
import pandas as pd

FEATURES = [
    "dokter_spesialis",
    "dokter",
    "dokter_gigi",
    "dokter_gigi_spesialis",
]

def load_workbook(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File dataset tidak ditemukan: {path}")
    required = [
        "Data_Master", "Hasil_K3", "Hasil_K4",
        "Evaluasi_K", "Profil_K3", "Profil_K4"
    ]
    book = pd.read_excel(path, sheet_name=None)
    missing = [sheet for sheet in required if sheet not in book]
    if missing:
        raise ValueError("Sheet wajib tidak ditemukan: " + ", ".join(missing))

    for sheet in ["Data_Master", "Hasil_K3", "Hasil_K4"]:
        df = book[sheet].copy()
        for col in FEATURES + ["tahun"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
        if "tahun" in df.columns:
            df["tahun"] = df["tahun"].astype("Int64")
        book[sheet] = df

    book["Evaluasi_K"] = book["Evaluasi_K"].copy()
    book["Evaluasi_K"]["K"] = pd.to_numeric(book["Evaluasi_K"]["K"], errors="coerce")
    return book

def get_cluster_column(k):
    return "cluster"

def filter_data(df, years=None, kinds=None, clusters=None):
    result = df.copy()
    if years:
        result = result[result["tahun"].isin(years)]
    else:
        result = result.iloc[0:0]
    if kinds:
        result = result[result["jenis_fasilitas"].isin(kinds)]
    else:
        result = result.iloc[0:0]
    if clusters is not None and "cluster" in result.columns:
        if clusters:
            result = result[result["cluster"].isin(clusters)]
        else:
            result = result.iloc[0:0]
    return result
