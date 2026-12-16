# Instrucciones para agentes

* No modificar nunca `coupled-harm-bo` ni ningún repositorio upstream; importar solo vía `reference/adapters`.
* Toda identidad nueva se valida primero por enumeración exacta (Fraction) con cero discrepancias.
* No usar `sorry`, `admit` ni axiomas propios en `formal/`; ejecutar `lake build` y revisar `Axioms.lean`.
* Etiquetar cada afirmación: DEM / LEAN / ENUM / CONJ / CONOCIDO (ver `docs/MATH_PHASE1_2.md`).
* Los datos de Coupled-Harm-BO son de desarrollo; nunca confirmatorios.
* No enviar, publicar preprints ni generar DOI sin autorización expresa del investigador.
* No incluir identificadores de modelos de IA en commits ni ficheros.
