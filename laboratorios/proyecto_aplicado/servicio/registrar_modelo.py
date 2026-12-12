"""Entrena y registra una versión del bosque en el registro del laboratorio."""
import sys
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from modelado.pipeline_proyecto import cargar_y_dividir, construir_preparacion
from modelado.datos_proyecto import cargar_desarrollo

NOMBRE = "grantmatch-laboratorios"


def registrar(minimo):
    x, v, y, real = cargar_y_dividir()
    _, origen = cargar_desarrollo()
    modelo = make_pipeline(construir_preparacion(), RandomForestClassifier(
        n_estimators=100, min_samples_leaf=minimo, random_state=42)).fit(x, y)
    ap = average_precision_score(real, modelo.predict_proba(v)[:, 1])
    mlflow.set_experiment(NOMBRE + "-registro")
    with mlflow.start_run():
        mlflow.log_params(dict(origen, min_samples_leaf=minimo, semilla=42))
        mlflow.log_metric("ap_val", ap)
        info = mlflow.sklearn.log_model(modelo, "modelo", registered_model_name=NOMBRE,
                                        pip_requirements=["scikit-learn==1.5.2", "pandas==2.2.2"])
    print("Version", info.registered_model_version, "AP", ap)


if __name__ == "__main__":
    registrar(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
