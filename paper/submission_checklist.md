# Lista de envío y elección de sede (fase 8)

**Estado: NO ENVIADO.** No se ha enviado el artículo, ni publicado preprint, ni generado DOI, ni aceptado
condiciones editoriales. Todo ello requiere la autorización expresa del investigador.

## 1. Requisitos editoriales verificados (páginas oficiales leídas el 18-12-2026)

| Sede | Hecho verificado | Fuente |
|---|---|---|
| **JMLR** | Sin tasas de publicación; acceso abierto; licencia CC-BY, copyright del autor | jmlr.org/author-info.html |
| JMLR | Obligatorio LaTeX con `jmlr2e.sty`; solo PDF; < 5 MB | ídem; jmlr.org/format/format.html |
| JMLR | > 35 páginas (con apéndices): revisión más lenta; > 50 exige justificación en la carta y puede rechazarse sin revisión | ídem |
| JMLR | No admite envío simultáneo a congresos u otras revistas; preprints (arXiv) permitidos | ídem |
| JMLR | Carta obligatoria: publicaciones solapadas, consentimiento, conflictos, 3–5 editores de acción, 3–5 revisores, palabras clave | ídem |
| JMLR | Portada: autor de correspondencia con dirección y correo; título corto ≤ 50 caracteres; 5 palabras clave; resumen ≤ 200 palabras | ídem |
| JMLR | Política sobre IA generativa: **no encontrada** en la página de autores | ídem |
| JMLR | Modelo de revisión (simple/doble ciego): **no encontrado** en las páginas leídas | — |
| **TMLR** | Doble ciego, revisión abierta (OpenReview), sin tasas, cualquier extensión, plantilla propia | jmlr.org/tmlr/author-guide.html, editorial-policies.html |
| TMLR | **No** acepta reutilización de texto, figuras o resultados de trabajos publicados o enviados en paralelo a otra sede archivada | editorial-policies.html |
| TMLR | LLM como herramienta permitida; autores plenamente responsables; los LLM no pueden ser autores | editorial-policies.html |
| Machine Learning (Springer) | **No verificado**: la página exige JavaScript | link.springer.com |
| Mathematics of Operations Research | **No verificado**: el servidor devolvió 403 | pubsonline.informs.org |
| AISTATS | **No verificado**: la web no muestra convocatoria vigente ("next meeting 2027") | aistats.org |

## 2. Recomendación de sede (decisión del investigador)

1. **JMLR (recomendada).** Encaja con "teoría general y evaluación extensa" (§25 del prompt): teoría de
   identificación y complejidad + estudio confirmatorio + formalización. Sin tasas. Extensión actual: 17 + 9 = 26
   páginas (< 35). **Riesgo:** el artículo previo del autor está en revisión en JMLR; hay que declararlo en la carta
   (punto 1) y decidir si conviene esperar su decisión (este trabajo se apoya en él).
2. **TMLR (alternativa).** Revisión rápida y abierta, pero su política prohíbe reutilizar **resultados** de un
   trabajo enviado en paralelo a otra sede archivada: el piloto y el marco experimental reutilizan los del artículo
   en revisión. Habría que comprobar con los editores si eso se considera reutilización.
3. **COLT / Mathematics of Operations Research.** Solo si se obtiene una cota inferior intrínseca (no solo para IS)
   o la caracterización exacta del conjunto identificado; hoy no.
4. No se recomienda NeurIPS/ICML: el resultado empírico es de robustez (no hay un método con ventaja), y el
   formato corto obligaría a sacar las demostraciones al apéndice.

## 3. Lista de comprobación antes de enviar

### Contenido
- [ ] Completar autor, afiliación, correo y título corto (portada de `main.tex`).
- [ ] Completar agradecimientos, financiación y conflictos (JMLR exige ambas declaraciones).
- [ ] Decidir y redactar la declaración de uso de herramientas de IA.
- [x] Resumen ≤ 200 palabras (179), 5 palabras clave, título corto de 46 caracteres.
- [x] Todas las cifras generadas desde `results/` (`scripts/make_paper_assets.py`).
- [x] Matriz afirmación–evidencia (`claim_evidence_matrix.csv`) y limitaciones (`limitations.md`).
- [ ] Atender los problemas mayores de `reviewer_2_report.md` (ver estado en ese informe y en el registro de cambios).
- [ ] Leer los textos completos pendientes (`novelty_assessment.md`, final) y verificar las referencias "classical".
- [ ] Revisión matemática por un experto humano independiente (la revisión interna es asistida por IA).

### Formato JMLR
- [x] `jmlr2e.sty` oficial (descargado del repositorio de JMLR). **Antes de enviar:** quitar la opción
  `preprint` y añadir `\jmlrheading` según la plantilla vigente.
- [x] PDF < 5 MB (main 0,5 MB; suplemento 0,4 MB).
- [ ] Unir artículo y suplemento en un solo PDF, o enviarlos como archivo comprimido.
- [ ] Carta de presentación en PDF o texto (borrador en `cover_letter.md`: completar editores y revisores).

### Reproducibilidad
- [x] `lake build` y `Axioms.lean` re-ejecutados (18-12-2026).
- [x] `pytest` (37) y `mypy` limpios.
- [ ] Decidir si se hace público el repositorio y si se archiva con DOI (**requiere autorización**).

### Autorizaciones pendientes del investigador
- [ ] Envío a la revista.
- [ ] Preprint (arXiv u otro).
- [ ] DOI / archivo permanente.
- [ ] Aceptación de cualquier condición editorial.
