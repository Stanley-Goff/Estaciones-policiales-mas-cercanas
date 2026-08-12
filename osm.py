import requests
import pandas as pd
import streamlit as st

from geopy.distance import geodesic


ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
]


QUERY = """
[out:json][timeout:20];

area["ISO3166-1"="HN"]->.searchArea;

(
    node["amenity"="police"](area.searchArea);
    way["amenity"="police"](area.searchArea);
);

out center;
"""


@st.cache_data(ttl=3600)
def obtener_estaciones():

    for endpoint in ENDPOINTS:

        try:

            response = requests.post(
                endpoint,
                data={"data": QUERY},
                timeout=20
            )

            if response.status_code != 200:
                continue

            data = response.json()

            estaciones = []

            for item in data.get("elements", []):

                tags = item.get("tags", {})

                lat = item.get("lat")
                lon = item.get("lon")

                if lat is None:
                    lat = item.get(
                        "center",
                        {}
                    ).get("lat")

                if lon is None:
                    lon = item.get(
                        "center",
                        {}
                    ).get("lon")

                if lat is None or lon is None:
                    continue

                estaciones.append({
                    "nombre": tags.get(
                        "name",
                        "Estación Policial / Posta"
                    ),
                    "ciudad": tags.get(
                        "addr:city",
                        tags.get(
                            "is_in:city",
                            "Honduras"
                        )
                    ),
                    "direccion": tags.get(
                        "addr:street",
                        "Sin dirección registrada"
                    ),
                    "latitud": lat,
                    "longitud": lon
                })

            if estaciones:
                return pd.DataFrame(estaciones)

        except Exception:
            continue

    return pd.DataFrame()


def obtener_estaciones_cercanas(
    latitud,
    longitud,
    estaciones,
    cantidad
):

    posicion_usuario = (
        latitud,
        longitud
    )

    df = estaciones.copy()

    def calcular_distancia(row):

        posicion_estacion = (
            row["latitud"],
            row["longitud"]
        )

        return round(
            geodesic(
                posicion_usuario,
                posicion_estacion
            ).kilometers,
            2
        )

    df["distancia_km"] = df.apply(
        calcular_distancia,
        axis=1
    )

    return (
        df
        .sort_values("distancia_km")
        .head(cantidad)
        .reset_index(drop=True)
    )