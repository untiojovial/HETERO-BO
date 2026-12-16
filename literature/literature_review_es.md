---
title: "HETERO-BO — Revisión bibliográfica de prioridad (Fase 0)"
date: "16-12-2026"
---

**Alcance y limitaciones.** Búsqueda dirigida con la herramienta web del entorno; se verificaron registros
bibliográficos y resúmenes, **no textos completos** (salvo el manuscrito propio). Ver `priority_audit.md`.

## 1. Estructura multiafín y diagonal

Que un polinomio lineal en cada variable alcanza sus extremos en vértices del cubo es clásico (Rosenberg 1972;
Boros y Hammer 2002). La restricción a la diagonal conserva solo las medias por peso de Hamming. En fiabilidad
de sistemas, la firma de Samaniego resume la estructura cuando los componentes son iid; Marichal, Mathonet y
Waldhauser (2011) prueban que la representación por firma vale para todo sistema coherente si y solo si los
estados son intercambiables, y Coolen y Coolen-Maturi (2012) introducen la firma de supervivencia para varios
tipos de componentes. Es el antecedente algebraico más cercano de nuestra pérdida de información diagonal.

## 2. Identificación parcial del daño

La fracción perjudicada no está identificada por las marginales: cotas agudas de Makarov y sucesores (Fan y
Park 2010, con correcciones posteriores señaladas por otros autores; Kallus 2022). En Coupled-Harm-BO el
acoplamiento es una elección del evaluador; en HETERO-BO mostramos que ni siquiera la familia escalar completa
de acoplamientos identifica la seguridad heterogénea. Nuestra cota de cruce está dominada por Makarov cuando
se conocen las marginales; no la hemos encontrado publicada.

## 3. Números aleatorios comunes en BO

Pearce, Poloczek y Branke (2022) modelan la semilla en el GP y usan el gradiente de conocimiento para decidir
cuándo reutilizar semillas. Su objetivo son medias (reducción de varianza); el nuestro, umbrales de daño
cuya definición cambia con el acoplamiento.

## 4. Muestreo de importancia

Mezclas defensivas (Hesterberg 1995; Owen y Zhou 2000) acotan los pesos; nuestra propuesta $\lambda=1/2$ es una
mezcla defensiva, y su optimalidad minimax para dos objetivos es elemental. En evaluación off-policy,
el IS condicional (Rowland et al. 2020) y el análisis por Monte Carlo condicional (Liu, Bacon y Brunskill
2020) eliminan factores irrelevantes; la reducción por solapamiento es una instancia estructural de esta idea.
Wang, Agarwal y Dudík (2017) dan cotas inferiores minimax del ECM: punto de partida para una cota inferior en $d$.
La desigualdad de Maurer (2003) da el certificado superior sin término de rango.

## 5. Robustez, transporte y control

Incertidumbre no rectangular en MDP (Goyal y Grand-Clément 2023) y transporte bicausal (Moulos 2020) son los
marcos naturales para máscaras dependientes de la historia (extensión futura).

## 6. Funciones booleanas

Ruido y *revealment* (Schramm y Steif 2010; O'Donnell, Saks, Schramm y Servedio 2005) para la vía de
sensibilidad (§14 del prompt), aún no desarrollada.

## 7. BO segura

SafeOpt (Sui et al. 2015) y DRBO (Kirschner et al. 2020) serán comparadores si se desarrolla el optimizador.

## 8. Conclusión

Contribución diferenciable como teoría de identificación y complejidad; riesgos altos en la parte algebraica
(fiabilidad) y en la identidad de IS. Detalle en `novelty_matrix.csv`.
