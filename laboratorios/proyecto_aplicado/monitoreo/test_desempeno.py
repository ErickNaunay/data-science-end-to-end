import pandas as pd

from monitoreo.desempeno import desempeno_confirmado, resumen_proxy


def test_resumen_proxy_y_desempeno_confirmado():
    pred = pd.DataFrame([
        {"id_prediccion": "p1", "momento": "2026-11-03T10:00:00", "version_modelo": "1", "probabilidad_vinculo": 0.80},
        {"id_prediccion": "p2", "momento": "2026-11-04T10:00:00", "version_modelo": "1", "probabilidad_vinculo": 0.02},
        {"id_prediccion": "p3", "momento": "2026-11-10T10:00:00", "version_modelo": "2", "probabilidad_vinculo": 0.50},
        {"id_prediccion": "p4", "momento": "2026-11-11T10:00:00", "version_modelo": "2", "probabilidad_vinculo": 0.01},
    ])
    etiquetas = pd.DataFrame([
        {"id_prediccion": "p1", "label": 1},
        {"id_prediccion": "p2", "label": 0},
        {"id_prediccion": "p3", "label": 1},
        {"id_prediccion": "p4", "label": 0},
    ])
    proxy = resumen_proxy(pred, umbral=0.10)
    assert len(proxy) == 2
    assert list(proxy["tasa_recomendacion"]) == [0.5, 0.5]

    desemp = desempeno_confirmado(pred, etiquetas, umbral=0.10)
    assert len(desemp) == 2
    assert (desemp["ap"] == 1.0).all()
    assert (desemp["recall"] == 1.0).all()
