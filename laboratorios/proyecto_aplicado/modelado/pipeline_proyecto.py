"""Preparación de pares publicación–financiamiento para validación interna."""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

if __package__:
    from .datos_proyecto import cargar_desarrollo
else:
    from datos_proyecto import cargar_desarrollo

OBJETIVO = "label"
NUMERICAS = ["antiguedad", "authors_count"]
CATEGORICAS = ["afinidad_campo"]
ENTRADAS = ["award_field_name", "work_field_name", "publication_year", "award_start_year", "authors_count"]


def agregar_features(datos):
    disponibles = datos["award_field_name"].notna() & datos["work_field_name"].notna()
    coinciden = datos["award_field_name"].eq(datos["work_field_name"]).fillna(False)
    return datos.assign(
        afinidad_campo=np.where(disponibles, np.where(coinciden, "igual", "distinto"), "desconocido"),
        antiguedad=datos["publication_year"] - datos["award_start_year"],
    )


def cargar_y_dividir():
    pares, _ = cargar_desarrollo()
    particion = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    ent, val = next(particion.split(pares, groups=pares["work_key"]))
    datos = agregar_features(pares)[NUMERICAS + CATEGORICAS]
    return datos.iloc[ent], datos.iloc[val], pares[OBJETIVO].iloc[ent], pares[OBJETIVO].iloc[val]


def construir_preparacion():
    return ColumnTransformer([
        ("numericas", Pipeline([
            ("imputar", SimpleImputer(strategy="median", keep_empty_features=True)),
            ("escalar", StandardScaler()),
        ]), NUMERICAS),
        ("categoricas", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAS),
    ])


if __name__ == "__main__":
    entrenamiento, validacion, _, _ = cargar_y_dividir()
    preparacion = construir_preparacion()
    print("Entrenamiento:", preparacion.fit_transform(entrenamiento).shape)
    print("Validación interna:", preparacion.transform(validacion).shape)
    print(preparacion.get_feature_names_out().tolist())
