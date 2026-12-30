"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques."""

import contextlib
import io
import runpy

import flota


def comprobar(numero, prueba):
    try:
        correcto = bool(prueba())
    except Exception:
        correcto = False
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")


def reiniciar_registro():
    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path("preparar_registro.py")


reiniciar_registro()
predicciones = flota.leer_predicciones()
esperadas = [p["id_prediccion"] for p in predicciones if p["version_modelo"] == 2 and p["entrada"]["barrio"] == "Cumbayá"]
replicas = [flota.Replica(f"r{i}") for i in range(3)]


def champion():
    return int(flota.cliente.get_model_version_by_alias(flota.NOMBRE, "champion").version)


def paso_3():
    flota.mover_champion()
    return champion() == 1 and flota.cliente.get_model_version(flota.NOMBRE, "2").tags.get("decision") == "retirada"


def paso_4():
    antes = flota.consistente(replicas)
    replicas[0].reiniciar()
    una = flota.consistente(replicas)
    for replica in replicas:
        replica.reiniciar()
    return antes is False and una is False and flota.consistente(replicas) is True


def paso_5():
    reiniciar_registro()
    nuevas = [flota.Replica(f"n{i}") for i in range(3)]
    return flota.rollback(nuevas) is True and {r.version for r in nuevas} == {1}


comprobar(1, lambda: [flota.linaje(p, predicciones)["commit"] for p in ("p000", "p030")] == ["a41c9e2", "7be0d15"] and len(flota.linaje("p000", predicciones)["huella_datos"]) == 12)
comprobar(2, lambda: flota.afectadas(predicciones, 2, "Cumbayá") == esperadas and len(esperadas) > 3)
comprobar(3, paso_3)
comprobar(4, paso_4)
comprobar(5, paso_5)
