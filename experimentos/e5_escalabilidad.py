"""
Experimento E5: Analisis Avanzado de Escalabilidad y Complejidad Temporal del Parser CYK
Ref: AIMA 4ta Ed., Seccion 24.2 - Complejidad teorica O(n^3 * |G|)
Mide de forma independiente la variacion de 'n' y la variacion de '|G|'
"""
import time
import csv
import random
from pathlib import Path
from ordenred.pcfg import PCFG
from ordenred.cyk import ParserCYK

RESULTADOS = Path("experimentos/resultados")
RESULTADOS.mkdir(parents=True, exist_ok=True)

def generar_oracion_artificial(longitud):
    acciones = ["permitir", "denegar", "bloquear"]
    protocolos = ["tcp", "udp", "icmp"]
    preposiciones = ["de", "desde", "a", "hacia"]
    ips = ["192.168.1.1", "10.0.0.1", "8.8.8.8"]
    puertos = ["puerto", "port", "80", "443"]
    
    tokens = [random.choice(acciones), random.choice(protocolos)]
    while len(tokens) < longitud:
        token_pool = preposiciones + ips + puertos + ["cualquiera", "todo", "-"]
        tokens.append(random.choice(token_pool))
    return tokens[:longitud]

def simular_variacion_longitud(gramatica):
    print("\n--- Fase 1: Evaluando variacion de longitud 'n' (O(n^3)) ---")
    parser = ParserCYK(gramatica)
    mediciones_n = []
    
    # Medimos longitudes desde 3 hasta 30
    for n in range(3, 31, 3):
        tokens = generar_oracion_artificial(n)
        
        # Warm-up
        parser.analizar(tokens, k=1)
        
        t_inicio = time.perf_counter()
        for _ in range(50):
            parser.analizar(tokens, k=1)
        t_fin = time.perf_counter()
        
        tiempo_promedio = (t_fin - t_inicio) / 50.0
        mediciones_n.append({
            "longitud_n": n,
            "tiempo_segundos": tiempo_promedio,
            "complejidad_teorica_n3": n**3
        })
        print(f"Longitud n={n:2} -> Tiempo promedio: {tiempo_promedio:.6f} s (n^3 = {n**3})")
    
    with open(RESULTADOS / "resultados_e5_longitud.csv", mode="w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=["longitud_n", "tiempo_segundos", "complejidad_teorica_n3"])
        escritor.writeheader()
        escritor.writerows(mediciones_n)

def simular_variacion_gramatica(gramatica_base):
    print("\n--- Fase 2: Evaluando variacion del tamaño de gramatica '|G|' (O(|G|)) ---")
    tokens_fijos = generar_oracion_artificial(12)
    mediciones_g = []
    
    porcentajes = [0.25, 0.50, 0.75, 1.00]
    total_reglas = len(gramatica_base.reglas)
    
    for pct in porcentajes:
        cant_reglas = max(1, int(total_reglas * pct))
        sub_gramatica = PCFG()
        # Copiamos usando los atributos nativos de ReglaPCFG
        for r in gramatica_base.reglas[:cant_reglas]:
            sub_gramatica.agregar_regla(r.izq, r.der, r.prob)
            
        parser = ParserCYK(sub_gramatica)
        parser.analizar(tokens_fijos, k=1)
        
        t_inicio = time.perf_counter()
        for _ in range(50):
            parser.analizar(tokens_fijos, k=1)
        t_fin = time.perf_counter()
        
        tiempo_promedio = (t_fin - t_inicio) / 50.0
        mediciones_g.append({
            "tamano_G": cant_reglas,
            "porcentaje": pct,
            "tiempo_segundos": tiempo_promedio
        })
        print(f"Gramatica |G|={cant_reglas:2} ({pct*100:.0f}%) -> Tiempo promedio: {tiempo_promedio:.6f} s")
        
    with open(RESULTADOS / "resultados_e5_gramatica.csv", mode="w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=["tamano_G", "porcentaje", "tiempo_segundos"])
        escritor.writeheader()
        escritor.writerows(mediciones_g)

def correr_experimento():
    print("Iniciando Experimento E5 Avanzado...")
    gramatica = PCFG.desde_archivo("src/ordenred/gramatica/reglas.pcfg")
    simular_variacion_longitud(gramatica)
    simular_variacion_gramatica(gramatica)
    print(f"\n¡Experimento E5 completado con exito! Datos guardados en {RESULTADOS}")

if __name__ == "__main__":
    correr_experimento()