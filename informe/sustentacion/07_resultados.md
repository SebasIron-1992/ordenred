# Ejercicio 10 · Intervalos de confianza y explicar una figura

Prepara: rol 7. Tiempo objetivo: 3 minutos por parte.

## Parte A · Intervalo t de cinco semillas

**Enunciado.** La exactitud de la intención con el 50 % de `train` salió, en las semillas 0–4:

| semilla | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| exactitud | 0,82 | 0,85 | 0,80 | 0,86 | 0,84 |

Dé la media y el intervalo de confianza del 95 %. Dato: t₀.₉₇₅,₄ = 2,776.

**Solución.**

1. Media:
   - x̄ = (0,82 + 0,85 + 0,80 + 0,86 + 0,84) / 5
   - x̄ = 4,17 / 5 = **0,834**
2. Desviaciones respecto a la media: −0,014; +0,016; −0,034; +0,026; +0,006.
3. Cuadrados:
   - 0,000196 + 0,000256 + 0,001156 + 0,000676 + 0,000036 = 0,00232
4. Varianza muestral (se divide entre n − 1 = 4):
   - s² = 0,00232 / 4 = 0,00058
   - s = 0,02408
5. Error estándar:
   - s/√n = 0,02408 / 2,236 = 0,01077
6. Semiancho:
   - 2,776 × 0,01077 = 0,0299
7. Intervalo:
   - IC 95 % = 0,834 ± 0,030 = **[0,804; 0,864]**

**Verificación.**

```bash
python3 -c "import sys; sys.path.insert(0,'experimentos'); import estadistica as e; print(e.intervalo_t([0.82,0.85,0.80,0.86,0.84]))"
```

Salida: media 0,834; ic_inf 0,8041; ic_sup 0,8639.

## Parte B · Intervalo de Wilson (E1)

**Enunciado.** En E1 el sistema acertó la regla en 45 de 50 órdenes. Dé el intervalo de Wilson del 95 % (z = 1,96).

**Solución.**

1. Proporción y términos que se repiten:
   - p̂ = 45/50 = 0,9
   - z² = 3,8416
   - z²/n = 0,07683
2. Denominador:
   - 1 + z²/n = 1,07683
3. Centro:
   - (p̂ + z²/2n) / den = (0,9 + 0,03842) / 1,07683 = 0,8715
4. Raíz:
   - √(p̂(1−p̂)/n + z²/4n²) = √(0,0018 + 0,000384) = √0,002184 = 0,04673
5. Semiancho:
   - z × 0,04673 / den = 1,96 × 0,04673 / 1,07683 = 0,0851
6. Intervalo:
   - IC 95 % = 0,8715 ± 0,0851 = **[0,786; 0,957]**

Note que **no** está centrado en 0,9: Wilson tira el centro hacia 0,5.

**Verificación.**
- Código: `e.intervalo_wilson(45, 50)` da (0,7864; 0,9565).
- Prueba: `tests/test_estadistica.py`.

## Parte C · Pendiente de E5 con dos puntos

**Enunciado.** El CYK tarda 1,0 ms con n = 8 y 7,6 ms con n = 16, con la misma gramática. ¿Qué exponente sugiere? ¿Es consistente con O(n³)?

**Solución.**
- Pendiente log-log: b = ln(7,6/1,0) / ln(16/8) = 2,028 / 0,693 ≈ **2,93**.
- Es consistente con O(n³): si el tiempo fuera exactamente c·n³, duplicar n multiplicaría el tiempo por 2³ = 8, y aquí se multiplicó por 7,6.
- Con n pequeño la pendiente sale algo menor que 3, porque pesan los costos fijos: tokenizar, crear la tabla y las reglas léxicas, que son O(n).

## Preguntas probables

- **¿Por qué t y no z?**
  - Con 5 semillas, σ es desconocida y se estima con s.
  - La media estandarizada con s sigue una t con n − 1 = 4 grados de libertad, que tiene colas más pesadas.
  - Usar 1,96 daría un intervalo demasiado estrecho: 2,776 / 1,96 ≈ 1,42 veces más angosto que el correcto.
- **¿Por qué E1 usa Wilson y no semillas?**
  - E1 es determinista: repetirlo con otra semilla da exactamente el mismo número.
  - La incertidumbre viene de qué órdenes cayeron en `test`, así que se trata como una proporción binomial.
  - Wilson no se sale de [0, 1] y no colapsa a ancho 0 cuando p̂ = 1, a diferencia del intervalo de Wald.
- **¿Qué significa el IC del 95 %?**
  - Si se repitiera el experimento muchas veces, el 95 % de los intervalos construidos así contendría la media verdadera.
  - **No** significa que haya un 95 % de probabilidad de que la media esté en *este* intervalo.
- **Figura E4 (curvas de aprendizaje): ¿por qué NB va mejor con poco entrenamiento?**
  - NB es generativo: estima cada P(palabra | intención) por separado con conteos y suavizado, y converge con pocos ejemplos (§24.1.6).
  - La regresión logística ajusta todos los pesos juntos. Necesita más datos, pero no supone independencia, así que con suficientes datos alcanza o supera a NB.
- **Figura E5: ¿por qué escala log-log?** Porque una ley de potencia t = c·nᵇ se vuelve una recta, log t = log c + b·log n, y su pendiente es el exponente b.
