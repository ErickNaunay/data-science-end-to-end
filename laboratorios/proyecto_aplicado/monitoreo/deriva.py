"""Monitor de deriva de datos (PSI) para el servicio de GrantMatch (laboratorios)."""
import numpy as np

MINIMO = 0.0001


def proporciones_numericas(valores, cortes):
    limpios = [v for v in valores if v is not None and not np.isnan(v)]
    if not limpios:
        return np.zeros(len(cortes) + 1)
    conteo, _ = np.histogram(limpios, bins=[-np.inf] + list(cortes) + [np.inf])
    return conteo / conteo.sum()


def proporciones_categoricas(valores, categorias):
    if not valores:
        return np.zeros(len(categorias))
    total = len(valores)
    return np.array([sum(1 for v in valores if v == c) / total for c in categorias], dtype=float)


def psi(referencia, actual, minimo=MINIMO):
    r = np.clip(np.asarray(referencia, dtype=float), minimo, None)
    a = np.clip(np.asarray(actual, dtype=float), minimo, None)
    return float(np.sum((a - r) * np.log(a / r)))


class MonitorDeDeriva:
    """Vigila PSI de antiguedad y afinidad_campo sobre una ventana móvil."""

    def __init__(self, referencia, ventana=300, umbral=0.45):
        self.referencia = referencia
        self.ventana = ventana
        self.umbral = umbral
        self.antiguedades = []
        self.afinidades = []

    def registrar(self, fila):
        self.antiguedades.append(fila.get("antiguedad"))
        self.afinidades.append(fila.get("afinidad_campo"))
        if len(self.afinidades) > self.ventana:
            self.antiguedades = self.antiguedades[-self.ventana:]
            self.afinidades = self.afinidades[-self.ventana:]

    def estado(self):
        n = len(self.afinidades)
        if n == 0:
            return {"pares_en_ventana": 0, "psi": {}, "alerta": False}
        p_ant = proporciones_numericas(self.antiguedades, self.referencia["antiguedad"]["cortes"])
        p_afi = proporciones_categoricas(self.afinidades, self.referencia["afinidad_campo"]["categorias"])
        psi_dict = {
            "antiguedad": round(psi(self.referencia["antiguedad"]["proporciones"], p_ant), 4),
            "afinidad_campo": round(psi(self.referencia["afinidad_campo"]["proporciones"], p_afi), 4),
        }
        alerta = n >= self.ventana and any(v > self.umbral for v in psi_dict.values())
        return {"pares_en_ventana": n, "psi": psi_dict, "alerta": bool(alerta)}
