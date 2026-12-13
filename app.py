import json
import os
import fitz
from google import genai
from pydantic import BaseModel, Field
import streamlit as st

st.set_page_config(page_title="AI Financial Due Diligence Engine", layout="wide")

st.title("📊 AI Financial Due Diligence & Valuation Engine")
st.markdown(
    "**Arquitectura Híbrida Institucional:** Extracción estructurada con LLM (Gemini) + Motor de Cálculo Determinista en Python + Generación de *Investment Memo* con trazabilidad por página."
)

# Sidebar para configuración
with st.sidebar:
    st.header("Configuración")
    api_key = st.text_input("Ingresa tu Gemini API Key", type="password")
    st.info("Tu API Key no se almacena; se usa únicamente en memoria durante esta sesión.")
    st.markdown("---")
    st.markdown("**Desarrollado por:** Manuel Alejandro Montoya Córdova")
    st.markdown("Lic. en Administración Financiera | AMIB Fig. 3 | CFA Level I Candidate")

# Esquema Pydantic
class EstadosFinancieros(BaseModel):
    empresa: str = Field(description="Nombre oficial de la emisora")
    anio_fiscal: str = Field(description="Año fiscal reportado, ej. FY2026")
    moneda_y_unidades: str = Field(description="Ej. USD en millones")
    ingresos: float = Field(description="Revenue del último año fiscal")
    costo_ventas: float = Field(description="Cost of revenue del último año fiscal")
    utilidad_operativa: float = Field(description="Operating income del último año fiscal")
    utilidad_neta: float = Field(description="Net income del último año fiscal")
    depreciacion_amortizacion: float = Field(description="Depreciation and amortization del Estado de Flujos de Efectivo")
    efectivo_e_inversiones_cp: float = Field(description="Suma de Cash and cash equivalents + Marketable securities")
    deuda_total: float = Field(description="Suma de Short-term debt + Long-term debt")
    capital_contable: float = Field(description="Total shareholders' equity")
    activos_totales: float = Field(description="Total assets")
    flujo_operativo: float = Field(description="Net cash provided by operating activities")
    capex: float = Field(description="Purchases of property and equipment (valor positivo)")
    citas_paginas: str = Field(description="Páginas exactas del PDF de donde se extrajo cada estado financiero")

def localizar_secciones(doc):
    paginas_fin = []
    paginas_riesgos = []
    paginas_mda = []
    for i in range(len(doc)):
        txt = doc[i].get_text()
        if ("Consolidated Statements of Income" in txt or "Consolidated Balance Sheets" in txt) and i > 20:
            paginas_fin.extend(range(max(0, i - 1), min(len(doc), i + 6)))
        if "Item 1A. Risk Factors" in txt and i > 15 and not paginas_riesgos:
            paginas_riesgos = list(range(i, min(len(doc), i + 6)))
        if "Item 7. Management's Discussion" in txt and i > 15 and not paginas_mda:
            paginas_mda = list(range(i, min(len(doc), i + 6)))
    paginas_fin = sorted(list(set(paginas_fin)))[:8] if paginas_fin else list(range(min(10, len(doc))))
    return paginas_fin, paginas_riesgos + paginas_mda

uploaded_file = st.file_uploader("Sube un Reporte Anual / Form 10-K en PDF", type=["pdf"])

if uploaded_file and api_key:
    if st.button("Ejecutar Due Diligence Automatizado", type="primary"):
        client = genai.Client(api_key=api_key)
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        
        with st.spinner("1/3 Navegando estructura del 10-K y extrayendo estados financieros..."):
            p_fin, p_cual = localizar_secciones(doc)
            texto_fin = "".join([f"\n--- PÁGINA PDF {p+1} ---\n" + doc[p].get_text() for p in p_fin])
            
            res_ext = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"Extrae con precisión contable absoluta las cifras del último año fiscal cerrado. No inventes datos.\n\n{texto_fin}",
                config={
                    "response_mime_type": "application/json",
                    "response_schema": EstadosFinancieros,
                    "temperature": 0.0,
                },
            )
            datos = json.loads(res_ext.text)

        with st.spinner("2/3 Ejecutando Motor Financiero Determinista en Python..."):
            ub = datos["ingresos"] - datos["costo_ventas"]
            mb = (ub / datos["ingresos"]) * 100
            ebitda = datos["utilidad_operativa"] + datos["depreciacion_amortizacion"]
            m_ebitda = (ebitda / datos["ingresos"]) * 100
            m_neto = (datos["utilidad_neta"] / datos["ingresos"]) * 100
            rot_act = datos["ingresos"] / datos["activos_totales"]
            apalanc = datos["activos_totales"] / datos["capital_contable"]
            roe = (m_neto / 100) * rot_act * apalanc * 100
            fcf = datos["flujo_operativo"] - datos["capex"]
            conv_fcf = (fcf / datos["utilidad_neta"]) * 100
            deuda_neta = datos["deuda_total"] - datos["efectivo_e_inversiones_cp"]

            metricas = {
                "Utilidad_Bruta": round(ub, 2),
                "Margen_Bruto_Pct": round(mb, 2),
                "EBITDA": round(ebitda, 2),
                "Margen_EBITDA_Pct": round(m_ebitda, 2),
                "Margen_Neto_Pct": round(m_neto, 2),
                "Rotacion_Activos_x": round(rot_act, 2),
                "Apalancamiento_Activos_Capital_x": round(apalanc, 2),
                "ROE_DuPont_Pct": round(roe, 2),
                "Free_Cash_Flow": round(fcf, 2),
                "Conversion_FCF_Utilidad_Neta_Pct": round(conv_fcf, 2),
                "Deuda_Neta": round(deuda_neta, 2),
            }

        with st.spinner("3/3 Redactando Investment Memo Ejecutivo con citas..."):
            texto_cual = "".join([f"\n--- PÁGINA PDF {p+1} ---\n" + doc[p].get_text() for p in p_cual])
            prompt_memo = f"""
            Actúa como Asociado Senior de Private Equity redactando un Investment Memo ejecutivo sobre {datos['empresa']} ({datos['anio_fiscal']}).
            Usa ÚNICAMENTE los datos auditados y las métricas calculadas abajo. Cita páginas exactas del PDF entre corchetes [PDF X].
            
            DATOS EXTRAÍDOS ({datos['citas_paginas']}): {json.dumps(datos)}
            MÉTRICAS PYTHON: {json.dumps(metricas)}
            TEXTO CUALITATIVO (ITEM 1A Y ITEM 7): {texto_cual}
            
            Incluye: 1. Tesis de Inversión, 2. Desempeño Financiero y Descomposición DuPont, 3. Catalizadores Operativos, 4. Riesgos Materiales y 5. Veredicto Preliminar.
            """
            res_memo = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt_memo,
                config={"temperature": 0.2},
            )

        st.success(f"Análisis completado para **{datos['empresa']} ({datos['anio_fiscal']})** — Fuentes auditadas: {datos['citas_paginas']}")
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Ingresos", f"${datos['ingresos']:,.0f}", f"Margen Bruto: {metricas['Margen_Bruto_Pct']}%")
        col2.metric("EBITDA", f"${metricas['EBITDA']:,.0f}", f"Margen: {metricas['Margen_EBITDA_Pct']}%")
        col3.metric("Free Cash Flow", f"${metricas['Free_Cash_Flow']:,.0f}", f"Conv. FCF: {metricas['Conversion_FCF_Utilidad_Neta_Pct']}%")
        col4.metric("ROE (DuPont)", f"{metricas['ROE_DuPont_Pct']}%", f"Deuda Neta: ${metricas['Deuda_Neta']:,.0f}")

        tab1, tab2, tab3 = st.tabs(["📄 Investment Memo Ejecutivo", "🧮 Motor Determinista & DuPont", "🔍 JSON Auditado (Trazabilidad)"])
        with tab1:
            st.markdown(res_memo.text)
        with tab2:
            st.json(metricas)
        with tab3:
            st.json(datos)
elif uploaded_file and not api_key:
    st.warning("Ingresa tu Gemini API Key en el panel izquierdo para ejecutar el análisis.")
