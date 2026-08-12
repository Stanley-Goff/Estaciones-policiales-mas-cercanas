import streamlit as st
import folium

from streamlit_js_eval import streamlit_js_eval
from streamlit_folium import st_folium


def obtener_ubicacion():

    ubicacion = streamlit_js_eval(

        js_expressions="""
        (() => {

            return new Promise((resolve) => {

                if (!navigator.geolocation) {

                    resolve({
                        error: "Geolocalización no soportada"
                    });

                    return;
                }

                navigator.geolocation.getCurrentPosition(

                    (position) => {

                        resolve({

                            latitude:
                                position.coords.latitude,

                            longitude:
                                position.coords.longitude,

                            accuracy:
                                position.coords.accuracy

                        });

                    },

                    (error) => {

                        resolve({
                            error: error.message
                        });

                    },

                    {
                        enableHighAccuracy: true,
                        timeout: 15000,
                        maximumAge: 0
                    }

                );

            });

        })()
        """,

        key="obtener_ubicacion"
    )

    return ubicacion


def mostrar_mapa(latitud, longitud):

    mapa = folium.Map(
        location=[
            latitud,
            longitud
        ],
        zoom_start=17,
        control_scale=True
    )

    folium.Marker(
        [
            latitud,
            longitud
        ],
        tooltip="Ubicación detectada",
        popup="Ubicación actual",
        icon=folium.Icon(
            color="blue",
            icon="user"
        )
    ).add_to(mapa)

    return st_folium(
        mapa,
        width=None,
        height=500,
        key="mapa"
    )