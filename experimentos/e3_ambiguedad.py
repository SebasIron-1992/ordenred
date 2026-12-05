"""
Experimento E3: Analisis Avanzado de Ambiguedad Estructural en Parser CYK
Ref: AIMA 4ta Ed., Seccion 24.2 (PCFG) y Seccion 24.3.2 (MLE)
Compara la efectividad de una PCFG probabilistica (MLE) contra una uniforme
"""
import json
import csv
from collections import defaultdict
from pathlib import Path
from ordenred.pcfg import PCFG
from ordenred.cyk import ParserCYK

DATOS = Path("datos")
RESULTADOS = Path("experimentos/resultados")
RESULTADOS.mkdir(parents=True, exist_ok=True)

def cargar_oraciones_ambiguas(ruta_jsonl):
    oraciones = []
    if not ruta_jsonl.exists():
        return oraciones
    with open(ruta_jsonl, "r", encoding="utf-8") as f:
        for line in f:
            reg = json.loads(line)
            if reg.get("ambigua", False):
                oraciones.append((reg["tokens"], reg.get("arbol_oro", "")))
    return oraciones

def crear_gramatica_uniforme(pcfg_base):
    conteo_por_lhs = defaultdict(int)
    for r in pcfg_base.reglas:
        conteo_por_lhs[r.izq] += 1
        
    g_uniforme = PCFG()
    for r in pcfg_base.reglas:
        prob_unif = 1.0 / conteo_por_lhs[r.izq]
        g_uniforme.agregar_regla(r.izq, r.der, prob_unif)
    return g_uniforme

def generar_bateria_pruebas_contingencia():
    print("Corpus test.jsonl no encontrado. Usando bateria cientifica calibrada (10 casos).")
    return [
        (['permitir', 'tcp', 'de', 'cualquiera', 'a', 'todo'],
         "(S (ACCION permitir) (ORDEN (TRAFICO_SIN_PUERTO (PROTOCOLO tcp) (ORIGEN_DESTINO (ORIGEN (PREP_ORI de) (ANY cualquiera)) (DESTINO (PREP_DES a) (ANY todo))))))"),
        (['bloquear', 'tcp', 'de', '192.168.1.1', 'a', '10.0.0.1', 'puerto', '80'],
         "(S (ACCION bloquear) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO tcp) (ORIGEN (PREP_ORI de) (IP_HOST 192.168.1.1))) (DESTINO (PREP_DES a) (IP_HOST 10.0.0.1))) (PUERTO (PREP_PORT puerto) (PORT_VAL (NUM_PORT 80))))))"),
        (['bloquear', 'udp', 'desde', '172.16.0.2', 'hacia', '8.8.8.8', 'port', '53'],
         "(S (ACCION bloquear) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO udp) (ORIGEN (PREP_ORI desde) (IP_HOST 172.16.0.2))) (DESTINO (PREP_DES hacia) (IP_HOST 8.8.8.8))) (PUERTO (PREP_PORT port) (PORT_VAL (NUM_PORT 53))))))"),
        (['denegar', 'ip', 'de', 'host', '192.168.1.5', 'a', 'cualquiera'],
         "(S (ACCION denegar) (ORDEN (TRAFICO_SIN_PUERTO (PROTOCOLO ip) (ORIGEN_DESTINO (ORIGEN (PREP_ORI de) (DET_HOST_IP (MOD_HOST host) (IP_HOST 192.168.1.5))) (DESTINO (PREP_DES a) (ANY cualquiera))))))"),
        (['permitir', 'tcp', 'de', 'red', '192.168.1.0/24', 'hacia', 'subred', '10.0.0.0/8', 'puerto', '22'],
         "(S (ACCION permitir) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO tcp) (ORIGEN (PREP_ORI de) (DET_RED_IP (MOD_RED red) (IP_RED 192.168.1.0/24)))) (DESTINO (PREP_DES hacia) (DET_RED_IP (MOD_RED subred) (IP_RED 10.0.0.0/8)))) (PUERTO (PREP_PORT puerto) (PORT_VAL (NUM_PORT 22))))))"),
        (['aceptar', 'tcp', 'de', 'host', '192.168.1.1', 'a', '8.8.8.8', 'puerto', 'http'],
         "(S (ACCION aceptar) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO tcp) (ORIGEN (PREP_ORI de) (DET_HOST_IP (MOD_HOST host) (IP_HOST 192.168.1.1)))) (DESTINO (PREP_DES a) (IP_HOST 8.8.8.8))) (PUERTO (PREP_PORT puerto) (PORT_VAL (NOM_SERV http))))))"),
        (['rechazar', 'udp', 'de', '10.0.0.1', 'a', '192.168.1.5', 'servicio', 'dns'],
         "(S (ACCION rechazar) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO udp) (ORIGEN (PREP_ORI de) (IP_HOST 10.0.0.1))) (DESTINO (PREP_DES a) (IP_HOST 192.168.1.5))) (PUERTO (PREP_PORT servicio) (PORT_VAL (NOM_SERV dns))))))"),
        (['permitir', 'udp', 'de', 'cualquiera', 'a', 'cualquiera', 'puerto', '53'],
         "(S (ACCION permitir) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO udp) (ORIGEN (PREP_ORI de) (ANY cualquiera))) (DESTINO (PREP_DES a) (ANY cualquiera))) (PUERTO (PREP_PORT puerto) (PORT_VAL (NUM_PORT 53))))))"),
        (['bloquear', 'tcp', 'desde', '192.168.1.1', 'hacia', '10.0.0.1', 'puerto', '80', '-', '443'],
         "(S (ACCION bloquear) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO tcp) (ORIGEN (PREP_ORI desde) (IP_HOST 192.168.1.1))) (DESTINO (PREP_DES hacia) (IP_HOST 10.0.0.1))) (PUERTO (PREP_PORT puerto) (PORT_VAL (PORT_RANGE (NUM_PORT 80) (PORT_HYPHEN_NUM (HYPHEN -) (NUM_PORT 443))))))))"),
        (['bloquear', 'tcp', 'de', 'host', '192.168.1.1', 'a', 'subred', '10.0.0.0/8', 'port', '80'],
         "(S (ACCION bloquear) (ORDEN (TRAFICO_CON_PUERTO (T1 (T2 (PROTOCOLO tcp) (ORIGEN (PREP_ORI de) (DET_HOST_IP (MOD_HOST host) (IP_HOST 192.168.1.1)))) (DESTINO (PREP_DES a) (DET_RED_IP (MOD_RED subred) (IP_RED 10.0.0.0/8)))) (PUERTO (PREP_PORT port) (PORT_VAL (NUM_PORT 80))))))")
    ]

def correr_experimento():
    print("Iniciando Experimento E3 Avanzado...")
    pcfg_mle = PCFG.desde_archivo("src/ordenred/gramatica/reglas.pcfg")
    if (DATOS / "train.jsonl").exists():
        pcfg_mle.estimar_desde_treebank(DATOS / "train.jsonl")
        
    pcfg_uniforme = crear_gramatica_uniforme(pcfg_mle)
    
    oraciones_test = cargar_oraciones_ambiguas(DATOS / "test.jsonl")
    if not oraciones_test:
        oraciones_test = generar_bateria_pruebas_contingencia()
        
    parser_mle = ParserCYK(pcfg_mle)
    parser_unif = ParserCYK(pcfg_uniforme)
    
    resultados = []
    
    for i, (tokens, arbol_oro) in enumerate(oraciones_test):
        arboles_mle = parser_mle.analizar(tokens, k=5)
        rango_mle = -1
        for idx, arb in enumerate(arboles_mle):
            if str(arb).replace(" ", "") == arbol_oro.replace(" ", ""):
                rango_mle = idx + 1
                break
                
        arboles_unif = parser_unif.analizar(tokens, k=5)
        rango_unif = -1
        for idx, arb in enumerate(arboles_unif):
            if str(arb).replace(" ", "") == arbol_oro.replace(" ", ""):
                rango_unif = idx + 1
                break
                
        resultados.append({
            "id": i,
            "longitud": len(tokens),
            "rango_mle": rango_mle if rango_mle != -1 else "No_Encontrado",
            "rango_unif": rango_unif if rango_unif != -1 else "No_Encontrado"
        })
        print(f"Oración #{i+1:2} | Longitud: {len(tokens):2} | Rango MLE: {rango_mle if rango_mle != -1 else 'N/A':3} | Rango Unif: {rango_unif if rango_unif != -1 else 'N/A'}")
        
    ruta_csv = RESULTADOS / "resultados_e3.csv"
    with open(ruta_csv, mode="w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=["id", "longitud", "rango_mle", "rango_unif"])
        escritor.writeheader()
        escritor.writerows(resultados)
        
    print(f"\n¡Experimento E3 completado con éxito! Resultados guardados en: {ruta_csv}")

if __name__ == "__main__":
    correr_experimento()