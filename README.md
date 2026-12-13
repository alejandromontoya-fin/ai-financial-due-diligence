# AI Financial Due Diligence & Valuation Engine

Sistema institucional de análisis financiero automatizado diseñado para flujos de trabajo de **Private Equity, Investment Banking y Equity Research**.

### Arquitectura Híbrida (Zero-Hallucination Math)
1. **Navegación Quirúrgica de SEC Filings (PyMuPDF):** Identifica automáticamente las secciones críticas dentro de reportes anuales (Form 10-K) de +150 páginas (*Item 1A Risk Factors*, *Item 7 MD&A* e *Item 8 Consolidated Financial Statements*).
2. **Extracción Estructurada Validada (Gemini API + Pydantic):** Extrae partidas auditadas bajo un esquema JSON estricto con temperatura `0.0` y trazabilidad exacta por número de página.
3. **Motor Financiero Determinista (Python):** Calcula márgenes operativos, EBITDA, Flujo de Caja Libre (FCF), Deuda Neta y Descomposición DuPont (ROE) mediante código determinista en Python, eliminando errores aritméticos de los LLMs.
4. **Síntesis Ejecutiva (Investment Memo):** Genera un memorando listo para Comité de Inversión cruzando métricas calculadas con catalizadores y riesgos materiales citados.

### Caso Piloto Validado: NVIDIA Corporation (FY2026 Form 10-K)
* **Ingresos:** $215,938 MDD | **Margen Bruto:** 71.07% | **Margen EBITDA:** 61.21%
* **Descomposición DuPont (ROE 76.33%):** Margen Neto (`55.60%`) × Rotación de Activos (`1.04x`) × Apalancamiento (`1.31x`)
* **Generación de Caja:** FCF de `$128,651 MDD` (Conversión sobre Utilidad Neta del `107.15%`) y Deuda Neta de `-$54,088 MDD`.
