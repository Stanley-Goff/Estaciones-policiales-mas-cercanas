import streamlit as st

from osm import (
    obtener_estaciones,
    obtener_estaciones_cercanas
)

from ubicacion import (
    obtener_ubicacion,
    mostrar_mapa
)


st.set_page_config(
    page_title="Estaciones policiales cercanas",
    page_icon=None,
    layout="wide"
)


# status
if "ubicacion" not in st.session_state:
    st.session_state.ubicacion = None

if "precision" not in st.session_state:
    st.session_state.precision = None

if "solicitar_ubicacion" not in st.session_state:
    st.session_state.solicitar_ubicacion = False

if "ubicacion_seleccionada" not in st.session_state:
    st.session_state.ubicacion_seleccionada = None


st.title("Estaciones policiales más cercanas")

st.write(
    "Obtén tu ubicación automáticamente o "
    "selecciona manualmente tu posición en el mapa."
)


# OBTENER UBICACIÓN

if st.button(
    "Obtener mi ubicación",
    type="primary",
    use_container_width=True
):

    st.session_state.solicitar_ubicacion = True


if (
    st.session_state.solicitar_ubicacion
    and st.session_state.ubicacion is None
):

    st.html("""
    <div class="location-loader">

        <div class="location-title">
            Obteniendo ubicación
        </div>

        <div class="location-text">
            Estamos solicitando tu ubicación al navegador...
        </div>

        <div class="progress-container">
            <div class="progress-bar"></div>
        </div>

    </div>
    """)

    ubicacion = obtener_ubicacion()

    if ubicacion is not None:

        if "error" in ubicacion:

            st.error(
                "No se pudo obtener la ubicación."
            )

            st.warning(
                f"Motivo: {ubicacion['error']}"
            )

            st.session_state.solicitar_ubicacion = False

        else:

            st.session_state.ubicacion = (
                float(ubicacion["latitude"]),
                float(ubicacion["longitude"])
            )

            st.session_state.precision = (
                float(ubicacion["accuracy"])
            )

            st.session_state.solicitar_ubicacion = False

            st.rerun()


# app

if st.session_state.ubicacion:

    latitud, longitud = st.session_state.ubicacion
    precision = st.session_state.precision


    # =====================================================
    # INFORMACIÓN DE UBICACIÓN
    # =====================================================

    st.success(
        "Ubicación obtenida correctamente."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Latitud",
            f"{latitud:.6f}"
        )

    with col2:

        st.metric(
            "Longitud",
            f"{longitud:.6f}"
        )

    with col3:

        if precision is not None:

            st.metric(
                "Precisión",
                f"{precision:.0f} m"
            )

        else:

            st.metric(
                "Precisión",
                "Manual"
            )


    # =====================================================
    # CANTIDAD DE ESTACIONES
    # =====================================================

    st.divider()

    st.subheader(
        "Cantidad de estaciones"
    )

    cantidad_estaciones = st.number_input(
        "¿Cuántas estaciones deseas visualizar?",
        min_value=1,
        max_value=100,
        value=5,
        step=1
    )


    # maps

    st.divider()

    st.subheader(
        "Corregir ubicación"
    )

    st.write(
        "Haz clic sobre el mapa para seleccionar "
        "manualmente tu ubicación."
    )

    resultado = mostrar_mapa(
        latitud,
        longitud
    )

    if resultado:

        punto = resultado.get(
            "last_clicked"
        )

        if punto:

            st.session_state.ubicacion_seleccionada = (
                punto["lat"],
                punto["lng"]
            )


    # ubicacion detectada

    if st.session_state.ubicacion_seleccionada:

        nueva_latitud, nueva_longitud = (
            st.session_state.ubicacion_seleccionada
        )

        st.info(
            f"Punto seleccionado: "
            f"{nueva_latitud:.6f}, "
            f"{nueva_longitud:.6f}"
        )

        if st.button(
            "Usar ubicación seleccionada",
            use_container_width=True
        ):

            st.session_state.ubicacion = (
                nueva_latitud,
                nueva_longitud
            )

            st.session_state.precision = None

            st.session_state.ubicacion_seleccionada = None

            st.rerun()


    # Coordenadas por definicion manual 

    st.divider()

    st.subheader(
        "Introducir coordenadas manualmente"
    )

    col1, col2 = st.columns(2)

    with col1:

        latitud_manual = st.number_input(
            "Latitud",
            value=float(latitud),
            format="%.6f"
        )

    with col2:

        longitud_manual = st.number_input(
            "Longitud",
            value=float(longitud),
            format="%.6f"
        )

    if st.button(
        "Usar estas coordenadas",
        use_container_width=True
    ):

        if (
            -90 <= latitud_manual <= 90
            and
            -180 <= longitud_manual <= 180
        ):

            st.session_state.ubicacion = (
                latitud_manual,
                longitud_manual
            )

            st.session_state.precision = None

            st.rerun()

        else:

            st.error(
                "Las coordenadas introducidas no son válidas."
            )


   
    st.divider()

    st.subheader(
        "Estaciones policiales más cercanas"
    )

    with st.spinner(
        "Buscando estaciones policiales..."
    ):

        estaciones = obtener_estaciones()


    if estaciones.empty:

        st.error(
            "No se pudieron obtener estaciones policiales "
            "desde OpenStreetMap."
        )

        st.stop()


    st.success(
        f"{len(estaciones)} estaciones obtenidas "
        "desde OpenStreetMap."
    )


    # Estimacion de distancias
 
    top_estaciones = obtener_estaciones_cercanas(
        latitud,
        longitud,
        estaciones,
        cantidad_estaciones
    )


    #visualizacion
    for indice, fila in top_estaciones.iterrows():

        st.markdown(
            f"### {indice + 1}. {fila['nombre']}"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                f"**Distancia:** "
                f"{fila['distancia_km']} km"
            )

            st.write(
                f"**Ciudad/Zona:** "
                f"{fila['ciudad']}"
            )

            st.write(
                f"**Dirección:** "
                f"{fila.get('direccion', 'No disponible')}"
            )

        with col2:

            st.write(
                f"**Coordenadas:** "
                f"{fila['latitud']:.6f}, "
                f"{fila['longitud']:.6f}"
            )

            maps_url = (
                "https://www.google.com/maps/dir/"
                f"{latitud},{longitud}/"
                f"{fila['latitud']},{fila['longitud']}"
            )

            st.link_button(
                "Obtener ruta",
                maps_url,
                type="primary"
            )

        st.divider()


else:

    st.info(
        "Pulsa 'Obtener mi ubicación' "
        "para comenzar."
    )