import streamlit as st
import pandas as pd

st.set_page_config(page_title="Gestor de Despiece de Armarios", layout="wide")

st.title("🪵 Gestor Profesional de Despiece de Armarios y Módulos")
st.write("Introduce los parámetros del proyecto y la aplicación calculará el despiece completo de manera automática.")

# --- 1. CABECERA GENERAL Y OBRA ---
st.header("1. Datos Generales y Obra")
col1, col2, col3 = st.columns(3)

with col1:
    nombre_proyecto = st.text_input("Nombre del Proyecto", "Armario Empotrado Salón")
    ancho_hueco_total = st.number_input("Ancho Total del Hueco (mm)", value=4000.0, step=10.0)
    altura_techo = st.number_input("Altura Total al Techo (mm)", value=2400.0, step=10.0)

with col2:
    fondo_armario = st.number_input("Fondo General (mm)", value=600.0, step=10.0)
    grosor_tablero = st.number_input("Grosor del Tablero Principal (mm)", value=18.0, step=1.0)
    num_modulos = st.number_input("Número de Módulos", min_value=1, max_value=10, value=3, step=1)

with col3:
    # Opciones de obra y montaje
    usa_tarima = st.checkbox("¿Lleva tarima de nivelación inferior?", value=True)
    altura_tarima = st.number_input("Altura Tarima (mm)", value=80.0 if usa_tarima else 0.0) if usa_tarima else 0.0

    usa_carpeta = st.checkbox("¿Lleva carpeta/remate superior al techo?", value=True)
    alto_carpeta = st.number_input("Alto Carpeta Superior (mm)", value=50.0 if usa_carpeta else 0.0) if usa_carpeta else 0.0

# --- TAPETAS LATERALES ---
st.subheader("Tapetas Laterales de Ajuste a Pared")
col_t1, col_t2, col_t3 = st.columns(3)
with col_t1:
    lleva_tapetas = st.checkbox("¿Lleva tapetas laterales de ajuste?", value=True)
with col_t2:
    ancho_tapeta_izq = st.number_input("Ancho Tapeta Izquierda (mm)", value=50.0 if lleva_tapetas else 0.0) if lleva_tapetas else 0.0
with col_t3:
    ancho_tapeta_der = st.number_input("Ancho Tapeta Derecha (mm)", value=50.0 if lleva_tapetas else 0.0) if lleva_tapetas else 0.0

# Cálculo del ancho útil para los módulos
ancho_util = ancho_hueco_total - ancho_tapeta_izq - ancho_tapeta_der
costados_intermedios_total = (num_modulos - 1) * grosor_tablero
ancho_disponible_modulos = ancho_util - costados_intermedios_total
ancho_modulo_individual = ancho_disponible_modulos / num_modulos if num_modulos > 0 else 0

st.info(f"📐 **Cálculo de Simetría:** Hueco útil de {ancho_util} mm repartido entre {num_modulos} módulos = **{ancho_modulo_individual:.1f} mm** de ancho por módulo (descontando tableros y tapetas).")

# --- 2. CONFIGURACIÓN POR MÓDULO ---
st.header("2. Configuración del Interior por Módulo")
piezas_despiece = []
altura_caja = altura_techo - altura_tarima - alto_carpeta

for i in range(1, num_modulos + 1):
    with st.expander(f"📦 Módulo {i} (Ancho simétrico: {ancho_modulo_individual:.1f} mm)", expanded=(i==1)):
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            material_caja = st.selectbox(f"Material Módulo {i}", ["Melamina Blanca 18mm", "Melamina Roble 18mm", "MDF 18mm"], key=f"mat_{i}")
            veta_caja = st.selectbox(f"Dirección Veta Módulo {i}", ["Vertical", "Horizontal", "Indiferente / Liso"], key=f"veta_{i}")
        with col_m2:
            num_baldas = st.number_input(f"Número de Baldas Módulo {i}", min_value=0, max_value=10, value=3, key=f"baldas_{i}")
            lleva_cajonera = st.checkbox(f"¿Lleva Cajonera en Módulo {i}?", value=False, key=f"caj_{i}")
        with col_m3:
            num_puertas = st.number_input(f"Número de Puertas Módulo {i}", min_value=0, max_value=4, value=2, key=f"puertas_{i}")
            if num_puertas > 0:
                mat_puerta = st.selectbox(f"Material Puertas M/ {i}", ["MDF Lacado Blanco 19mm", "Melamina Diseño 18mm"], key=f"mat_p_{i}")
                veta_puerta = st.selectbox(f"Veta Puertas M/ {i}", ["Vertical", "Horizontal", "Indiferente / Liso"], key=f"veta_p_{i}")

        # Laterales
        piezas_despiece.append({
            "Módulo": f"Módulo {i}", "Pieza": "Lateral (Izquierdo/Derecho)", "Material": material_caja,
            "Cantidad": 2, "Largo (mm)": altura_caja, "Ancho (mm)": fondo_armario, "Veta": veta_caja
        })
        # Base y Tapa
        piezas_despiece.append({
            "Módulo": f"Módulo {i}", "Pieza": "Base / Tapa Superior", "Material": material_caja,
            "Cantidad": 2, "Largo (mm)": ancho_modulo_individual, "Ancho (mm)": fondo_armario, "Veta": veta_caja
        })
        # Baldas
        if num_baldas > 0:
            ancho_balda = ancho_modulo_individual - (2 * grosor_tablero)
            piezas_despiece.append({
                "Módulo": f"Módulo {i}", "Pieza": "Balda Interior", "Material": material_caja,
                "Cantidad": num_baldas, "Largo (mm)": ancho_balda, "Ancho (mm)": fondo_armario - 30, "Veta": veta_caja
            })
        # Puertas
        if num_puertas > 0:
            ancho_puerta = (ancho_modulo_individual / num_puertas) - 4
            piezas_despiece.append({
                "Módulo": f"Módulo {i}", "Pieza": "Puerta Abatible", "Material": mat_puerta,
                "Cantidad": num_puertas, "Largo (mm)": altura_caja - 4, "Ancho (mm)": ancho_puerta, "Veta": veta_puerta
            })

# --- 3. PIEZAS GENERALES DE OBRA ---
if lleva_tapetas:
    if ancho_tapeta_izq > 0:
        piezas_despiece.append({"Módulo": "Obra / General", "Pieza": "Tapeta Lateral Izquierda", "Material": "Melamina A juego", "Cantidad": 1, "Largo (mm)": altura_techo, "Ancho (mm)": ancho_tapeta_izq, "Veta": "Vertical"})
    if ancho_tapeta_der > 0:
        piezas_despiece.append({"Módulo": "Obra / General", "Pieza": "Tapeta Lateral Derecha", "Material": "Melamina A juego", "Cantidad": 1, "Largo (mm)": altura_techo, "Ancho (mm)": ancho_tapeta_der, "Veta": "Vertical"})

if usa_carpeta and alto_carpeta > 0:
    piezas_despiece.append({"Módulo": "Obra / General", "Pieza": "Carpeta / Friso Superior", "Material": "Melamina A juego", "Cantidad": 1, "Largo (mm)": ancho_hueco_total, "Ancho (mm)": alto_carpeta, "Veta": "Horizontal"})

if usa_tarima and altura_tarima > 0:
    piezas_despiece.append({"Módulo": "Obra / General", "Pieza": "Zócalo / Tarima Inferior", "Material": "Tablero Base", "Cantidad": 2, "Largo (mm)": ancho_hueco_total, "Ancho (mm)": altura_tarima, "Veta": "Indiferente / Liso"})

# --- 4. RESULTADO FINAL ---
st.header("3. Lista de Corte y Despiece Final")
df_despiece = pd.DataFrame(piezas_despiece)

if not df_despiece.empty:
    st.dataframe(df_despiece, use_container_width=True)
    st.success("✅ ¡Despiece calculado con éxito!")
else:
    st.warning("Configura al menos un módulo para ver el despiece.")
