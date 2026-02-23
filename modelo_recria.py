import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import math

# ─────────────────────────────────────────────
# CONFIGURACIÓN DE PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Modelo Recría Pastoril",
    page_icon="🐂",
    layout="wide"
)

# ─────────────────────────────────────────────
# FUNCIÓN PARA GENERAR PDF RESUMEN
# ─────────────────────────────────────────────
def generar_pdf_resumen(df, res_mensual, res_estacional, params):
    """Genera un PDF con el resumen de la simulación"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib.units import cm
    import io
    import os

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TitleCustom', parent=styles['Title'],
                              fontSize=18, spaceAfter=20, textColor=colors.HexColor("#2E75B5")))
    styles.add(ParagraphStyle(name='SubtitleCustom', parent=styles['Heading2'],
                              fontSize=13, spaceAfter=10, textColor=colors.HexColor("#2E75B5")))
    styles.add(ParagraphStyle(name='SmallText', parent=styles['Normal'],
                              fontSize=8, textColor=colors.grey))

    story = []

    # Logo si existe
    logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
    if not os.path.exists(logo_path):
        logo_path = os.path.join(os.path.dirname(__file__), "logo.jpg")
    if os.path.exists(logo_path):
        try:
            logo = Image(logo_path, width=4*cm, height=2*cm)
            logo.hAlign = 'CENTER'
            story.append(logo)
            story.append(Spacer(1, 10))
        except:
            pass

    # Título
    story.append(Paragraph("Modelo Recría Pastoril", styles['TitleCustom']))
    story.append(Paragraph(f"Fecha: {params['fecha_gen']}", styles['SmallText']))
    story.append(Spacer(1, 15))

    # Parámetros
    story.append(Paragraph("Parámetros de simulación", styles['SubtitleCustom']))
    param_data = [
        ["Parámetro", "Valor"],
        ["Fecha ingreso", params['fecha_ingreso']],
        ["PV ingreso", f"{params['pv_ingreso']} kg"],
        ["ADPV objetivo", f"{params['adpv_objetivo']} kg/d"],
        ["PC objetivo", f"{params['pc_objetivo']} kg/cab"],
        ["Escenario forrajero", params['escenario']],
        ["ADPV invierno", f"{params['adpv_inv']} kg/d"],
        ["ADPV primavera", f"{params['adpv_pri']} kg/d"],
        ["ADPV verano", f"{params['adpv_ver']} kg/d"],
        ["ADPV otoño", f"{params['adpv_oto']} kg/d"],
    ]
    t = Table(param_data, colWidths=[8*cm, 6*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2E75B5")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
    ]))
    story.append(t)
    story.append(Spacer(1, 15))

    # Resultados clave
    story.append(Paragraph("Resultados", styles['SubtitleCustom']))
    res_data = [
        ["Indicador", "Valor"],
        ["PV salida", f"{params['pv_final']:.0f} kg"],
        ["Fecha salida", params['fecha_salida']],
        ["Días de recría", f"{params['dias_recria']} d"],
        ["CMS total", f"{params['cms_total']:.0f} kgMS/cab"],
        ["CMS medio", f"{params['cms_medio']:.1f} kgMS/d"],
        ["PV medio", f"{params['pv_medio']:.0f} kg"],
    ]
    t2 = Table(res_data, colWidths=[8*cm, 6*cm])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#27AE60")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
    ]))
    story.append(t2)
    story.append(Spacer(1, 15))

    # Resumen mensual
    story.append(Paragraph("Resumen mensual", styles['SubtitleCustom']))
    meses_nombre = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                    7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}
    header_m = ["Mes", "Días", "PV medio", "ADPV", "CMS", "Bal.E", "Bal.PB", "PB%"]
    rows_m = [header_m]
    for idx, row in res_mensual.iterrows():
        rows_m.append([
            meses_nombre.get(idx, str(idx)),
            f"{row['dias']:.0f}",
            f"{row['PV_medio']:.0f}",
            f"{row['ADPV']:.2f}",
            f"{row['CMS_diario']:.1f}",
            f"{row['balance_E']:.1f}",
            f"{row['balance_PB']:.0f}",
            f"{row['PB_pct']:.1f}",
        ])
    t3 = Table(rows_m, colWidths=[2*cm, 1.5*cm, 2*cm, 1.8*cm, 2*cm, 2*cm, 2*cm, 1.5*cm])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2E75B5")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(t3)
    story.append(Spacer(1, 15))

    # Resumen estacional
    story.append(Paragraph("Requerimientos por estación", styles['SubtitleCustom']))
    header_e = ["Estación", "Días", "PV medio", "CMS total", "Bal.E", "Bal.PB"]
    rows_e = [header_e]
    for idx, row in res_estacional.iterrows():
        rows_e.append([
            idx.capitalize(),
            f"{row['dias']:.0f}",
            f"{row['PV_medio']:.0f}",
            f"{row['CMS_total']:.0f}",
            f"{row['balance_E_medio']:.1f}",
            f"{row['balance_PB_medio']:.0f}",
        ])
    t4 = Table(rows_e, colWidths=[3*cm, 2*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
    t4.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#FF8C00")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ]))
    story.append(t4)

    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("Modelo de recría pastoril sobre Gatton Panic | Requerimientos NRC 2016", styles['SmallText']))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

# ─────────────────────────────────────────────
# DATOS BASE: CALIDAD NUTRICIONAL GATTON PANIC
# ─────────────────────────────────────────────
# Mes numérico → calidad nutricional por escenario
# Fuente: hoja "Calidad nutricional" del Excel original

CALIDAD_NUTRICIONAL = {
    "media": {
        7:  {"MS": 52.5, "DMS": 40,   "PB": 3,    "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
        8:  {"MS": 65,   "DMS": 40,   "PB": 3,    "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
        9:  {"MS": 65,   "DMS": 35,   "PB": 3,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
        10: {"MS": 60,   "DMS": 35,   "PB": 3,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
        11: {"MS": 60,   "DMS": 40,   "PB": 3,    "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
        12: {"MS": 35,   "DMS": 60,   "PB": 11,   "EM": 2.1624, "ENm": 1.3034, "ENg": 0.7303, "DMI_pct": 2.5142},
        1:  {"MS": 27.5, "DMS": 60,   "PB": 13,   "EM": 2.1624, "ENm": 1.3034, "ENg": 0.7303, "DMI_pct": 2.5142},
        2:  {"MS": 32.5, "DMS": 52.5, "PB": 10,   "EM": 1.8921, "ENm": 1.0493, "ENg": 0.4965, "DMI_pct": 2.4598},
        3:  {"MS": 32.5, "DMS": 52.5, "PB": 8,    "EM": 1.8921, "ENm": 1.0493, "ENg": 0.4965, "DMI_pct": 2.4598},
        4:  {"MS": 32.5, "DMS": 50,   "PB": 6,    "EM": 1.8020, "ENm": 0.9621, "ENg": 0.4152, "DMI_pct": 2.4195},
        5:  {"MS": 42.5, "DMS": 40,   "PB": 3.5,  "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
        6:  {"MS": 52.5, "DMS": 40,   "PB": 3,    "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
    },
    "mínima": {
        7:  {"MS": 50,   "DMS": 35,   "PB": 2,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
        8:  {"MS": 60,   "DMS": 35,   "PB": 2,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
        9:  {"MS": 60,   "DMS": 30,   "PB": 2,    "EM": 1.0812, "ENm": 0.2132, "ENg": 0.0,    "DMI_pct": 1.6192},
        10: {"MS": 50,   "DMS": 30,   "PB": 2,    "EM": 1.0812, "ENm": 0.2132, "ENg": 0.0,    "DMI_pct": 1.6192},
        11: {"MS": 50,   "DMS": 35,   "PB": 2,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
        12: {"MS": 20,   "DMS": 55,   "PB": 6,    "EM": 1.9822, "ENm": 1.1352, "ENg": 0.5761, "DMI_pct": 2.4887},
        1:  {"MS": 25,   "DMS": 55,   "PB": 10,   "EM": 1.9822, "ENm": 1.1352, "ENg": 0.5761, "DMI_pct": 2.4887},
        2:  {"MS": 30,   "DMS": 50,   "PB": 8,    "EM": 1.8020, "ENm": 0.9621, "ENg": 0.4152, "DMI_pct": 2.4195},
        3:  {"MS": 30,   "DMS": 50,   "PB": 6,    "EM": 1.8020, "ENm": 0.9621, "ENg": 0.4152, "DMI_pct": 2.4195},
        4:  {"MS": 30,   "DMS": 45,   "PB": 4,    "EM": 1.6218, "ENm": 0.7837, "ENg": 0.2473, "DMI_pct": 2.3028},
        5:  {"MS": 40,   "DMS": 35,   "PB": 2,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
        6:  {"MS": 50,   "DMS": 35,   "PB": 2,    "EM": 1.2614, "ENm": 0.4096, "ENg": 0.0,    "DMI_pct": 1.9079},
    },
    "máxima": {
        7:  {"MS": 55,   "DMS": 45,   "PB": 4,    "EM": 1.6218, "ENm": 0.7837, "ENg": 0.2473, "DMI_pct": 2.3028},
        8:  {"MS": 70,   "DMS": 45,   "PB": 4,    "EM": 1.6218, "ENm": 0.7837, "ENg": 0.2473, "DMI_pct": 2.3028},
        9:  {"MS": 70,   "DMS": 40,   "PB": 4,    "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
        10: {"MS": 70,   "DMS": 40,   "PB": 4,    "EM": 1.4416, "ENm": 0.5997, "ENg": 0.0720, "DMI_pct": 2.1339},
        11: {"MS": 70,   "DMS": 45,   "PB": 4,    "EM": 1.6218, "ENm": 0.7837, "ENg": 0.2473, "DMI_pct": 2.3028},
        12: {"MS": 50,   "DMS": 65,   "PB": 16,   "EM": 2.3426, "ENm": 1.4670, "ENg": 0.8785, "DMI_pct": 2.4996},
        1:  {"MS": 30,   "DMS": 65,   "PB": 16,   "EM": 2.3426, "ENm": 1.4670, "ENg": 0.8785, "DMI_pct": 2.4996},
        2:  {"MS": 35,   "DMS": 55,   "PB": 12,   "EM": 1.9822, "ENm": 1.1352, "ENg": 0.5761, "DMI_pct": 2.4887},
        3:  {"MS": 35,   "DMS": 55,   "PB": 10,   "EM": 1.9822, "ENm": 1.1352, "ENg": 0.5761, "DMI_pct": 2.4887},
        4:  {"MS": 35,   "DMS": 55,   "PB": 8,    "EM": 1.9822, "ENm": 1.1352, "ENg": 0.5761, "DMI_pct": 2.4887},
        5:  {"MS": 45,   "DMS": 45,   "PB": 5,    "EM": 1.6218, "ENm": 0.7837, "ENg": 0.2473, "DMI_pct": 2.3028},
        6:  {"MS": 55,   "DMS": 45,   "PB": 4,    "EM": 1.6218, "ENm": 0.7837, "ENg": 0.2473, "DMI_pct": 2.3028},
    },
}

# Estaciones por mes
ESTACION_MES = {
    7: "invierno", 8: "invierno", 9: "invierno",
    10: "primavera", 11: "primavera", 12: "primavera",
    1: "verano", 2: "verano", 3: "verano",
    4: "otoño", 5: "otoño", 6: "otoño",
}

# ─────────────────────────────────────────────
# FUNCIONES DEL MODELO NRC
# ─────────────────────────────────────────────

def calcular_req_NEm(pv):
    """Requerimiento de energía neta de mantenimiento (Mcal/d) - NRC"""
    return 0.077 * ((pv * 0.96) ** 0.75)

def calcular_req_NEg(pv, adpv):
    """Requerimiento de energía neta de ganancia (Mcal/d) - NRC"""
    return 0.0635 * ((pv * 0.891) ** 0.75) * ((adpv * 0.956) ** 1.097)

def calcular_req_PB(req_NEm):
    """Requerimiento de proteína bruta (g/d) - NRC simplificado"""
    return req_NEm * 60

def get_calidad_mes(mes, escenario):
    """Obtiene calidad nutricional del Gatton para un mes y escenario"""
    return CALIDAD_NUTRICIONAL[escenario][mes]

def simular_recria(fecha_ingreso, pv_ingreso, adpv_objetivo, pc_objetivo, escenario, adpv_estacional):
    """
    Simula la recría día a día usando modelo NRC.
    
    adpv_estacional: dict con ADPV esperado por estación 
        {"invierno": 0.4, "primavera": 0.5, "verano": 0.7, "otoño": 0.5}
    adpv_objetivo: se usa solo para calcular DOG_max = PC / ADPV
    """
    # DOG máximo teórico (basado en ADPV objetivo promedio)
    dog_max = pc_objetivo / adpv_objetivo
    pv_final_esperado = pv_ingreso + pc_objetivo

    registros = []
    fecha = fecha_ingreso
    pv = pv_ingreso
    dog = 0

    while dog <= dog_max and dog < 730:  # máximo 2 años
        mes = fecha.month
        estacion = ESTACION_MES[mes]
        cal = get_calidad_mes(mes, escenario)

        # ADPV estacional (la ganancia real esperada por estación)
        adpv_e = adpv_estacional[estacion]

        # Requerimientos NRC
        req_NEm = calcular_req_NEm(pv)
        req_NEg = calcular_req_NEg(pv, adpv_e)
        req_E_total = req_NEm + req_NEg
        req_PB = calcular_req_PB(req_NEm)

        # Oferta nutricional del recurso forrajero
        ENm_oferta = cal["ENm"]
        ENg_oferta = cal["ENg"]
        PB_pct = cal["PB"]
        DMI_pct = cal["DMI_pct"]
        EM_oferta = cal["EM"]

        # Consumo potencial (kgMS/d)
        cms_pot = pv * (DMI_pct / 100)

        # Oferta energética y proteica
        oferta_E = (ENm_oferta + ENg_oferta) * cms_pot
        oferta_PB = (PB_pct / 100) * cms_pot * 1000  # g/d

        # Balances
        balance_E = oferta_E - req_E_total
        balance_PB = oferta_PB - req_PB

        # DMIR (demanda de MS para cubrir requerimiento, kgMS/d)
        if ENm_oferta > 0 and ENg_oferta > 0:
            dmir = (req_NEm / ENm_oferta) + (req_NEg / ENg_oferta)
        elif ENm_oferta > 0:
            dmir = req_NEm / ENm_oferta
        else:
            dmir = cms_pot * 2  # caso extremo

        registros.append({
            "DOG": dog,
            "fecha": fecha,
            "mes": mes,
            "estacion": estacion,
            "PV": round(pv, 1),
            "ADPV_e": adpv_e,
            "req_NEm": round(req_NEm, 3),
            "req_NEg": round(req_NEg, 3),
            "req_E_total": round(req_E_total, 3),
            "req_PB": round(req_PB, 1),
            "ENm_oferta": round(ENm_oferta, 4),
            "ENg_oferta": round(ENg_oferta, 4),
            "EM_oferta": round(EM_oferta, 4),
            "PB_pct": PB_pct,
            "DMI_pct": round(DMI_pct, 4),
            "CMS_pot": round(cms_pot, 2),
            "oferta_E": round(oferta_E, 3),
            "oferta_PB": round(oferta_PB, 1),
            "balance_E": round(balance_E, 3),
            "balance_PB": round(balance_PB, 1),
            "DMIR": round(dmir, 2),
        })

        # Avanzar un día: el PV sube por la ganancia estacional real
        pv += adpv_e
        fecha += timedelta(days=1)
        dog += 1

    df = pd.DataFrame(registros)
    return df


def resumen_estacional(df):
    """Genera resumen de requerimientos por estación"""
    resumen = df.groupby("estacion").agg(
        dias=("DOG", "count"),
        PV_medio=("PV", "mean"),
        CMS_total=("CMS_pot", "sum"),
        CMS_diario_medio=("CMS_pot", "mean"),
        req_E_medio=("req_E_total", "mean"),
        oferta_E_medio=("oferta_E", "mean"),
        balance_E_medio=("balance_E", "mean"),
        balance_PB_medio=("balance_PB", "mean"),
    ).round(1)

    # Ordenar estaciones
    orden = ["otoño", "invierno", "primavera", "verano"]
    resumen = resumen.reindex([e for e in orden if e in resumen.index])
    return resumen


def resumen_mensual(df):
    """Genera resumen mensual"""
    resumen = df.groupby("mes").agg(
        dias=("DOG", "count"),
        PV_medio=("PV", "mean"),
        ADPV=("ADPV_e", "mean"),
        CMS_diario=("CMS_pot", "mean"),
        req_E=("req_E_total", "mean"),
        oferta_E=("oferta_E", "mean"),
        balance_E=("balance_E", "mean"),
        req_PB=("req_PB", "mean"),
        oferta_PB=("oferta_PB", "mean"),
        balance_PB=("balance_PB", "mean"),
        PB_pct=("PB_pct", "first"),
        DMS=("DMI_pct", "first"),
    ).round(2)

    # Nombres de meses
    meses_nombre = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                    7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}
    resumen["mes_nombre"] = resumen.index.map(meses_nombre)
    return resumen


# ─────────────────────────────────────────────
# SIDEBAR - PARÁMETROS
# ─────────────────────────────────────────────
st.sidebar.markdown("")

# Logo
import os
logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
if not os.path.exists(logo_path):
    logo_path = os.path.join(os.path.dirname(__file__), "logo.jpg")
if os.path.exists(logo_path):
    col_logo_l, col_logo_c, col_logo_r = st.sidebar.columns([1, 2, 1])
    with col_logo_c:
        st.image(logo_path, use_container_width=True)

st.sidebar.markdown("<h3 style='text-align: center; margin-top: -10px;'>Modelo Recría Pastoril</h3>", unsafe_allow_html=True)
st.sidebar.markdown("---")

st.sidebar.subheader("📋 Parámetros del animal")
fecha_ingreso = st.sidebar.date_input(
    "Fecha de ingreso",
    value=datetime(2026, 5, 15),
    format="DD/MM/YYYY"
)
pv_ingreso = st.sidebar.number_input(
    "Peso vivo ingreso (kg)",
    min_value=100, max_value=350, value=200, step=5
)
adpv_objetivo = st.sidebar.slider(
    "ADPV objetivo (kg/d)",
    min_value=0.2, max_value=1.2, value=0.6, step=0.05
)
pc_objetivo = st.sidebar.number_input(
    "Producción de carne objetivo (kg/cab)",
    min_value=30, max_value=250, value=130, step=5
)

st.sidebar.markdown("---")
st.sidebar.subheader("🌿 Recurso forrajero")
escenario = st.sidebar.selectbox(
    "Escenario de calidad forrajera",
    options=["media", "mínima", "máxima"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("📊 ADPV estacional (kg/d)")
st.sidebar.caption("Ganancia diaria esperada por estación")
adpv_inv = st.sidebar.number_input("Invierno", min_value=0.0, max_value=1.5, value=0.5, step=0.05, format="%.2f")
adpv_pri = st.sidebar.number_input("Primavera", min_value=0.0, max_value=1.5, value=0.5, step=0.05, format="%.2f")
adpv_ver = st.sidebar.number_input("Verano", min_value=0.0, max_value=1.5, value=0.5, step=0.05, format="%.2f")
adpv_oto = st.sidebar.number_input("Otoño", min_value=0.0, max_value=1.5, value=0.5, step=0.05, format="%.2f")

adpv_estacional = {
    "invierno": adpv_inv,
    "primavera": adpv_pri,
    "verano": adpv_ver,
    "otoño": adpv_oto,
}

# ─────────────────────────────────────────────
# SIMULACIÓN
# ─────────────────────────────────────────────
fecha_ing = datetime.combine(fecha_ingreso, datetime.min.time())
df = simular_recria(fecha_ing, pv_ingreso, adpv_objetivo, pc_objetivo, escenario, adpv_estacional)

# Resultados clave
pv_final = df["PV"].iloc[-1]
fecha_salida = df["fecha"].iloc[-1]
dias_recria = len(df)
cms_total = df["CMS_pot"].sum()
cms_medio = df["CMS_pot"].mean()
pv_medio = df["PV"].mean()

# ─────────────────────────────────────────────
# LAYOUT PRINCIPAL
# ─────────────────────────────────────────────
st.title("Modelo de Recría Pastoril sobre Gatton Panic")

# Métricas resumen
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("PV ingreso", f"{pv_ingreso} kg")
with col2:
    st.metric("PV salida", f"{pv_final:.0f} kg")
with col3:
    st.metric("Días de recría", f"{dias_recria} d")
with col4:
    st.metric("Fecha salida", fecha_salida.strftime("%d/%m/%Y"))
with col5:
    st.metric("CMS total", f"{cms_total:.0f} kgMS/cab")

col6, col7, col8, col9, col10 = st.columns(5)
with col6:
    st.metric("PC objetivo", f"{pc_objetivo} kg/cab")
with col7:
    st.metric("ADPV", f"{adpv_objetivo} kg/d")
with col8:
    st.metric("PV medio", f"{pv_medio:.0f} kg")
with col9:
    st.metric("CMS medio", f"{cms_medio:.1f} kgMS/d")
with col10:
    dog_max = pc_objetivo / adpv_objetivo
    st.metric("DOG máx", f"{dog_max:.0f} d")

st.markdown("---")

# ─────────────────────────────────────────────
# GRÁFICO 1: CURVA DE PESO VIVO
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Curva de Peso Vivo",
    "⚡ Balance Energético",
    "🧪 Balance Proteico",
    "📊 Resumen Mensual"
])

with tab1:
    fig_pv = go.Figure()
    fig_pv.add_trace(go.Scatter(
        x=df["fecha"], y=df["PV"],
        mode="lines",
        name="Peso Vivo",
        line=dict(color="#2E86AB", width=3),
        hovertemplate="Fecha: %{x|%d/%m/%Y}<br>PV: %{y:.0f} kg<extra></extra>"
    ))

    # Colorear fondo por estación
    colores_estacion = {
        "otoño": "rgba(255, 165, 0, 0.08)",
        "invierno": "rgba(100, 149, 237, 0.08)",
        "primavera": "rgba(50, 205, 50, 0.08)",
        "verano": "rgba(255, 69, 0, 0.08)",
    }

    # Agrupar por estación para colorear
    estacion_actual = df["estacion"].iloc[0]
    inicio_est = df["fecha"].iloc[0]
    for i in range(1, len(df)):
        if df["estacion"].iloc[i] != estacion_actual or i == len(df) - 1:
            fig_pv.add_vrect(
                x0=inicio_est, x1=df["fecha"].iloc[i],
                fillcolor=colores_estacion.get(estacion_actual, "rgba(0,0,0,0)"),
                layer="below", line_width=0,
                annotation_text=estacion_actual.capitalize(),
                annotation_position="top left",
                annotation_font_size=10,
                annotation_font_color="gray",
            )
            estacion_actual = df["estacion"].iloc[i]
            inicio_est = df["fecha"].iloc[i]

    fig_pv.update_layout(
        title="Evolución del Peso Vivo",
        xaxis_title="Fecha",
        yaxis_title="Peso Vivo (kg)",
        height=450,
        hovermode="x unified",
        template="plotly_white"
    )
    st.plotly_chart(fig_pv, use_container_width=True)

# ─────────────────────────────────────────────
# GRÁFICO 2: BALANCE ENERGÉTICO
# ─────────────────────────────────────────────
with tab2:
    fig_e = make_subplots(specs=[[{"secondary_y": True}]])

    fig_e.add_trace(go.Scatter(
        x=df["fecha"], y=df["req_E_total"],
        mode="lines", name="Requerimiento E (Mcal/d)",
        line=dict(color="#E74C3C", width=2),
    ), secondary_y=False)

    fig_e.add_trace(go.Scatter(
        x=df["fecha"], y=df["oferta_E"],
        mode="lines", name="Oferta E (Mcal/d)",
        line=dict(color="#27AE60", width=2),
    ), secondary_y=False)

    fig_e.add_trace(go.Bar(
        x=df["fecha"], y=df["balance_E"],
        name="Balance E (Mcal/d)",
        marker_color=df["balance_E"].apply(
            lambda x: "rgba(39,174,96,0.4)" if x >= 0 else "rgba(231,76,60,0.4)"
        ),
    ), secondary_y=False)

    fig_e.update_layout(
        title="Balance Energético Diario (Requerimiento vs Oferta)",
        xaxis_title="Fecha",
        yaxis_title="Mcal/d",
        height=450,
        hovermode="x unified",
        template="plotly_white",
        barmode="overlay"
    )
    st.plotly_chart(fig_e, use_container_width=True)

    # Meses con déficit
    deficit_e = df[df["balance_E"] < 0]
    if len(deficit_e) > 0:
        meses_deficit = deficit_e["mes"].unique()
        meses_nombre = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                        7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}
        nombres = [meses_nombre[m] for m in sorted(meses_deficit)]
        st.warning(f"⚠️ Déficit energético en: {', '.join(nombres)} ({len(deficit_e)} días)")
    else:
        st.success("✅ Sin déficit energético durante toda la recría")

# ─────────────────────────────────────────────
# GRÁFICO 3: BALANCE PROTEICO
# ─────────────────────────────────────────────
with tab3:
    fig_pb = make_subplots(specs=[[{"secondary_y": True}]])

    fig_pb.add_trace(go.Scatter(
        x=df["fecha"], y=df["req_PB"],
        mode="lines", name="Requerimiento PB (g/d)",
        line=dict(color="#E74C3C", width=2),
    ), secondary_y=False)

    fig_pb.add_trace(go.Scatter(
        x=df["fecha"], y=df["oferta_PB"],
        mode="lines", name="Oferta PB (g/d)",
        line=dict(color="#8E44AD", width=2),
    ), secondary_y=False)

    fig_pb.add_trace(go.Bar(
        x=df["fecha"], y=df["balance_PB"],
        name="Balance PB (g/d)",
        marker_color=df["balance_PB"].apply(
            lambda x: "rgba(142,68,173,0.4)" if x >= 0 else "rgba(231,76,60,0.4)"
        ),
    ), secondary_y=False)

    fig_pb.update_layout(
        title="Balance Proteico Diario (Requerimiento vs Oferta)",
        xaxis_title="Fecha",
        yaxis_title="g PB/d",
        height=450,
        hovermode="x unified",
        template="plotly_white",
        barmode="overlay"
    )
    st.plotly_chart(fig_pb, use_container_width=True)

    deficit_pb = df[df["balance_PB"] < 0]
    if len(deficit_pb) > 0:
        meses_deficit_pb = deficit_pb["mes"].unique()
        meses_nombre = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                        7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}
        nombres_pb = [meses_nombre[m] for m in sorted(meses_deficit_pb)]
        st.warning(f"⚠️ Déficit proteico en: {', '.join(nombres_pb)} ({len(deficit_pb)} días) → considerar suplementación proteica")
    else:
        st.success("✅ Sin déficit proteico durante toda la recría")

# ─────────────────────────────────────────────
# TAB 4: RESUMEN MENSUAL
# ─────────────────────────────────────────────
with tab4:
    res_mensual = resumen_mensual(df)

    col_izq, col_der = st.columns(2)

    with col_izq:
        st.subheader("Resumen mensual")
        display_cols = ["mes_nombre", "dias", "PV_medio", "ADPV", "CMS_diario",
                        "balance_E", "balance_PB", "PB_pct"]
        display_names = {
            "mes_nombre": "Mes", "dias": "Días", "PV_medio": "PV medio (kg)",
            "ADPV": "ADPV (kg/d)", "CMS_diario": "CMS (kgMS/d)",
            "balance_E": "Bal. E (Mcal/d)", "balance_PB": "Bal. PB (g/d)",
            "PB_pct": "PB forr. (%)"
        }
        df_display = res_mensual[display_cols].rename(columns=display_names)
        st.dataframe(df_display, use_container_width=True, hide_index=True)

    with col_der:
        st.subheader("Requerimientos por estación")
        res_est = resumen_estacional(df)
        res_est_display = res_est[["dias", "PV_medio", "CMS_total", "balance_E_medio", "balance_PB_medio"]].copy()
        res_est_display.columns = ["Días", "PV medio (kg)", "CMS total (kgMS)", "Bal. E (Mcal/d)", "Bal. PB (g/d)"]
        res_est_display.index = res_est_display.index.str.capitalize()
        st.dataframe(res_est_display, use_container_width=True)

        # Gráfico de barras CMS por estación
        fig_est = go.Figure()
        colores = {"Otoño": "#FF8C00", "Invierno": "#4169E1", "Primavera": "#32CD32", "Verano": "#FF4500"}
        for est in res_est_display.index:
            fig_est.add_trace(go.Bar(
                x=[est], y=[res_est_display.loc[est, "CMS total (kgMS)"]],
                name=est,
                marker_color=colores.get(est, "gray"),
                text=f"{res_est_display.loc[est, 'CMS total (kgMS)']:.0f}",
                textposition="auto"
            ))
        fig_est.update_layout(
            title="Requerimiento MS por estación (kgMS/cab)",
            yaxis_title="kgMS/cab",
            height=350,
            showlegend=False,
            template="plotly_white"
        )
        st.plotly_chart(fig_est, use_container_width=True)

# ─────────────────────────────────────────────
# CALIDAD FORRAJERA
# ─────────────────────────────────────────────
st.markdown("---")
with st.expander("🌿 Calidad nutricional del Gatton Panic (escenario seleccionado)", expanded=False):
    cal_data = CALIDAD_NUTRICIONAL[escenario]
    meses_nombre = {1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                    7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"}
    cal_rows = []
    for m in [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6]:
        c = cal_data[m]
        cal_rows.append({
            "Mes": meses_nombre[m],
            "MS (%)": c["MS"],
            "DMS (%)": c["DMS"],
            "PB (%)": c["PB"],
            "EM (Mcal/kgMS)": round(c["EM"], 2),
            "ENm (Mcal/kgMS)": round(c["ENm"], 3),
            "ENg (Mcal/kgMS)": round(c["ENg"], 3),
            "DMI (%PV)": round(c["DMI_pct"], 2),
        })
    df_cal = pd.DataFrame(cal_rows)
    st.dataframe(df_cal, use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
# DESCARGA CSV
# ─────────────────────────────────────────────
st.markdown("---")
st.subheader("📥 Descargas")
col_dl1, col_dl2, col_dl3, col_dl4 = st.columns(4)
with col_dl1:
    # Generar PDF
    pdf_params = {
        "fecha_gen": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "fecha_ingreso": fecha_ingreso.strftime("%d/%m/%Y"),
        "pv_ingreso": pv_ingreso,
        "adpv_objetivo": adpv_objetivo,
        "pc_objetivo": pc_objetivo,
        "escenario": escenario,
        "adpv_inv": adpv_inv,
        "adpv_pri": adpv_pri,
        "adpv_ver": adpv_ver,
        "adpv_oto": adpv_oto,
        "pv_final": pv_final,
        "fecha_salida": fecha_salida.strftime("%d/%m/%Y"),
        "dias_recria": dias_recria,
        "cms_total": cms_total,
        "cms_medio": cms_medio,
        "pv_medio": pv_medio,
    }
    res_m = resumen_mensual(df)
    res_e = resumen_estacional(df)
    pdf_bytes = generar_pdf_resumen(df, res_m, res_e, pdf_params)
    st.download_button(
        "⬇️ Resumen PDF",
        pdf_bytes,
        f"recria_resumen_{escenario}_{pv_ingreso}kg_{adpv_objetivo}adpv.pdf",
        "application/pdf"
    )
with col_dl2:
    csv_diario = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Simulación diaria (CSV)",
        csv_diario,
        f"recria_diaria_{escenario}_{pv_ingreso}kg_{adpv_objetivo}adpv.csv",
        "text/csv"
    )
with col_dl3:
    csv_mensual = resumen_mensual(df).to_csv().encode("utf-8")
    st.download_button(
        "⬇️ Resumen mensual (CSV)",
        csv_mensual,
        f"recria_mensual_{escenario}_{pv_ingreso}kg.csv",
        "text/csv"
    )
with col_dl4:
    csv_estacional = resumen_estacional(df).to_csv().encode("utf-8")
    st.download_button(
        "⬇️ Resumen estacional (CSV)",
        csv_estacional,
        f"recria_estacional_{escenario}_{pv_ingreso}kg.csv",
        "text/csv"
    )

# Footer
st.markdown("---")
st.caption("Modelo de recría pastoril sobre Gatton Panic | Requerimientos NRC 2016 | Calidad forrajera Chaco Semiárido")
