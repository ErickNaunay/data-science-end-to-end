"""Acceso de solo lectura a los pares de GrantMatch. Define GRANTMATCH_ROOT antes de ejecutar."""
import hashlib
import json
import os
from pathlib import Path

import pandas as pd


def cargar_desarrollo():
    """Devuelve pares de 2017–2024 y metadatos verificables, sin abrir el test."""
    raiz = Path(os.environ["GRANTMATCH_ROOT"]) / "pset_3"
    procesados = raiz / "data" / "processed"
    train = procesados / "pares_train.parquet"
    if train.is_file():
        archivo = train
        manifiesto = procesados / "manifest.json"
        fuente = "desarrollo completo"
    else:
        archivo = raiz / "tests" / "fixtures" / "pares_muestra.parquet"
        manifiesto = archivo.with_name("manifest_muestra.json")
        fuente = "muestra funcional"
    contrato = json.loads(manifiesto.read_text(encoding="utf-8"))
    with archivo.open("rb") as flujo:
        huella = hashlib.file_digest(flujo, "sha256").hexdigest()
    if huella != contrato["sha256"]:
        raise ValueError("La huella del parquet difiere del manifiesto")
    pares = pd.read_parquet(archivo)
    if (len(pares) != contrato["filas"] or pares["work_key"].nunique() != contrato["publicaciones"]
            or pares["label"].sum() != contrato["positivos"] or not pares["label"].isin([0, 1]).all()
            or pares[["work_key", "award_key"]].isna().any().any()
            or pares.duplicated(["work_key", "award_key"]).any()):
        raise ValueError("Los pares incumplen el contrato de claves, etiquetas o conteos")
    desarrollo = pares["publication_year"].between(2017, 2024)
    if fuente == "desarrollo completo" and not desarrollo.all():
        raise ValueError("Hay años fuera de desarrollo en pares_train")
    return pares.loc[desarrollo].copy(), {"fuente": fuente, "sha256": huella}
