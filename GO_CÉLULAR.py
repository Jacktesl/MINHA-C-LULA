import streamlit as st
import pandas as pd
from math import radians, sin, cos, sqrt, atan2
import requests
import folium
from streamlit_folium import st_folium
import time




# --- Função de distância ---
def distancia_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c


# --- Carregar base do Excel ---
celulas = pd.read_excel("Pasta.xlsx")


def corrigir_coord(valor, is_lat=True):
    if pd.isna(valor):
        return None
    valor = str(valor).strip().replace(",", ".")

    # --- caso já válido ---
    try:
        num = float(valor)
        if is_lat and -90 <= num <= 90:
            return num
        if not is_lat and -180 <= num <= 180:
            return num
    except:
        pass

    # --- muitos pontos (ex: -23.549.750 -> -23.549750) ---
    if valor.count(".") > 1:
        valor = valor.replace(".", "", valor.count(".") - 1)
        try:
            return float(valor)
        except:
            pass

    # --- número colado (ex: -23555905 -> -23.555905) ---
    if "." not in valor and len(valor) >= 8:
        valor = valor[:3] + "." + valor[3:]
        try:
            return float(valor)
        except:
            pass

    # --- fallback final: divide por 1e6 ---
    try:
        return float(valor) / 1e6
    except:
        return None


# --- aplica separando lat/lon ---
celulas["lat"] = celulas["lat"].apply(lambda x: corrigir_coord(x, is_lat=True))
celulas["lon"] = celulas["lon"].apply(lambda x: corrigir_coord(x, is_lat=False))



# --- Token do Mapbox ---
MAPBOX_TOKEN = "pk.eyJ1IjoiamFja21lbmV6ZXMiLCJhIjoiY21ldXRnOTNwMDVvMzJpcHd5dTd0YXoyeSJ9.3fsHVNdtFL5t1HyulEEqLA"

# --- Estilo customizado ---
st.markdown(
    """
    <style>
    body, .stApp {
        background-color: #000000;
        color: #FFFFFF;
        font-family: 'Montserrat', sans-serif;
    }

    h1 {
        color: #B8860B;
        text-align: center;
        font-size: 48px;
        font-weight: bold;
        text-shadow: 2px 2px 4px #222222;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: white;
        font-size: 18px;
        margin-bottom: 25px;
    }

    .stTextInput>div>div>input {
        background-color: #111111;
        color: white;
        border: 2px solid #B8860B;
        border-radius: 12px;
        padding: 12px;
        font-weight: bold;
        font-size: 16px;
        transition: 0.3s;
    }
    .stTextInput>div>div>input:focus {
        border-color: #FFD700;
        box-shadow: 0 0 10px #B8860B;
    }

    .stButton>button {
        background-color: #B8860B;
        color: black;
        border-radius: 15px;
        font-weight: bold;
        padding: 12px 30px;
        font-size: 18px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #FFD700;
        color: black;
        transform: scale(1.05);
        cursor: pointer;
        box-shadow: 0 0 15px #B8860B;
    }

    .folium-popup-content {
        font-family: 'Montserrat', sans-serif;
    }

    /* 🔧 Ajustes para celular */
    @media (max-width: 768px) {
        h1 {
            font-size: 28px !important;
        }
        .subtitle {
            font-size: 14px !important;
            margin-bottom: 15px;
        }
        .stTextInput>div>div>input {
            font-size: 14px !important;
            padding: 8px !important;
        }
        .stButton>button {
            font-size: 14px !important;
            padding: 8px 18px !important;
        }
        img {
            max-width: 120px !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)



# --- Logo centralizado com radar avançado ---
logo_url = "https://i.imgur.com/u2Bcgza.png"

st.markdown(f"""
<style>
/* Animação de radar com múltiplas ondas */
@keyframes radarPulse {{
  0% {{
    box-shadow: 0 0 0 0 rgba(255, 215, 0, 0.5),
                0 0 0 0 rgba(255, 215, 0, 0.3),
                0 0 0 0 rgba(255, 215, 0, 0.1);
  }}
  70% {{
    box-shadow: 0 0 0 15px rgba(255, 215, 0, 0),
                0 0 0 25px rgba(255, 215, 0, 0),
                0 0 0 35px rgba(255, 215, 0, 0);
  }}
  100% {{
    box-shadow: 0 0 0 0 rgba(255, 215, 0, 0),
                0 0 0 0 rgba(255, 215, 0, 0),
                0 0 0 0 rgba(255, 215, 0, 0);
  }}
}}

.radar-logo {{
    border-radius: 50%;
    border: 4px solid #FFD700;
    animation: radarPulse 2.5s infinite;
}}
</style>

<div style="text-align:center;">
    <img src="{logo_url}" class="radar-logo" style="max-width:180px; margin-bottom:15px;">
    <div style='color:#FFD700; font-size:30px; font-weight:bold;
        background: -webkit-linear-gradient(#FFD700,#B8860B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 2px 2px 4px #222222;
        margin-top:0px;'>
        GERAÇÃO PROFÉTICA
    </div>
</div>
""", unsafe_allow_html=True)









# --- Título centralizado ---
st.markdown(f"""
<style>
@keyframes lupaPremium {{
  0%   {{ transform: translateX(-10px) translateY(0px) scale(1); text-shadow: 0 0 2px #FFD700; }}
  20%  {{ transform: translateX(-5px) translateY(-3px) scale(1.1); text-shadow: 0 0 6px #FFD700; }}
  40%  {{ transform: translateX(0px)  translateY(0px) scale(1); text-shadow: 0 0 2px #FFD700; }}
  60%  {{ transform: translateX(5px)  translateY(-3px) scale(1.1); text-shadow: 0 0 6px #FFD700; }}
  80%  {{ transform: translateX(10px) translateY(0px) scale(1); text-shadow: 0 0 2px #FFD700; }}
  100% {{ transform: translateX(-10px) translateY(0px) scale(1); text-shadow: 0 0 2px #FFD700; }}
}}

.premium-lupa {{
  display: inline-block;
  animation: lupaPremium 2s infinite ease-in-out;
  color: #FFD700;
  font-size: 24px;
}}

.ai-description {{
  text-align: center;
  font-size: 16px;
  color: #FFD700;
  font-weight: 600;
  margin-top: 5px;
  font-style: italic;
}}
</style>

<h2 style='text-align:center; font-size:20px; margin-top:-5px;'>
    <span class="premium-lupa">🔎</span> Buscador de Células GP
</h2>

""", unsafe_allow_html=True)




# --- Link do Instagram abaixo do cabeçalho ---
st.markdown("""
<div style='text-align:center; margin-bottom:20px;'>
    <a href="https://www.instagram.com/geracaoprofeticasp/" target="_blank" 
       style="color:#FFD700; font-weight:bold; font-size:18px; text-decoration:none;">
        📸 Siga-nos no Instagram
    </a>
</div>
""", unsafe_allow_html=True)


# --- Placeholder para o aviso acima da busca ---
aviso_dist_placeholder = st.empty()

# --- Sessão para manter estado do botão ---
if "buscar_click" not in st.session_state:
    st.session_state.buscar_click = False
if "query_text" not in st.session_state:
    st.session_state.query_text = ""

# --- Campo de busca ---
query_input = st.text_input("📍 Digite seu endereço completo:", st.session_state.query_text)

if st.button("Buscar"):
    st.session_state.buscar_click = True
    st.session_state.query_text = query_input

    with st.container():
        st.info("⏳ Aguarde, 🤖 GerAI está buscando a célula mais próxima...")
        time.sleep(6)


# --- Executa a busca ---
if st.session_state.buscar_click and st.session_state.query_text:
    query = st.session_state.query_text
    url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{query}.json"
    params = {"access_token": MAPBOX_TOKEN, "autocomplete": "true", "language": "pt", "limit": 5}
    response = requests.get(url, params=params).json()
    sugestoes = [item["place_name"] for item in response.get("features", [])]

    if sugestoes:
        escolha = st.selectbox("Sugestões encontradas:", sugestoes)

        if escolha:
            feature = next(item for item in response["features"] if item["place_name"] == escolha)
            lat, lon = feature["geometry"]["coordinates"][1], feature["geometry"]["coordinates"][0]

            st.write(f"📍 Você selecionou: **{escolha}**")

            celulas["distancia_km"] = celulas.apply(
                lambda row: distancia_km(lat, lon, row["lat"], row["lon"]), axis=1
            )
            mais_proxima = celulas.sort_values("distancia_km").iloc[0]

            # --- Mostrar aviso se a célula mais próxima estiver a mais de 50 km ---
            if float(mais_proxima['distancia_km']) > 50:
                aviso_dist_placeholder.markdown(f"""
                <div style="
                    background-color:#2b0000;
                    color:#ffdddd;
                    border: 2px solid #ff3333;
                    border-radius:10px;
                    padding:12px;
                    text-align:center;
                    font-weight:700;
                    margin-bottom:10px;">
                    ❗️ <span style="color:#ff6666; font-weight:900;">ATENÇÃO:</span>
                    <span style="color:#ffffff; font-weight:700;"> A célula mais próxima está a aproximadamente {int(mais_proxima['distancia_km'])} km.</span>
                    <br>
                    <span style="color:#ffdddd; font-weight:600;">Considere passar a coordenada completa (latitude, longitude) para que a IA seja mais exata.</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                # remove qualquer aviso anterior
                aviso_dist_placeholder.markdown("", unsafe_allow_html=True)

            # --- Links externos ---
            waze_link = f"https://waze.com/ul?ll={mais_proxima['lat']},{mais_proxima['lon']}&navigate=yes"
            maps_link = f"https://www.google.com/maps?q={mais_proxima['lat']},{mais_proxima['lon']}"
            uber_link = f"https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff[latitude]={mais_proxima['lat']}&dropoff[longitude]={mais_proxima['lon']}"
            nove_link = f"https://www.99app.com/maps?to={mais_proxima['lat']},{mais_proxima['lon']}"

            # --- Caixinha com info ---
            st.markdown(f"""
            <div style='background-color:#111111; border: 2px solid #FFD700; border-radius:15px; padding:20px; color:#FFD700; margin-bottom:20px;'>
                <h3 style='color:#FFD700; font-weight:bold; text-align:center;'>📍 Célula mais próxima</h3>
                <p><b>Nome:</b> {mais_proxima['nome']}</p>
                <p><b>Endereço:</b> {mais_proxima['endereco']}</p>
                <p><b>📅 Dia/Horário:</b> {mais_proxima['dia']} às {mais_proxima['horario']}</p>
                <p><b>👤 Líder:</b> {mais_proxima['lider 1']}</p>
                <p><b>👤 Líder:</b> {mais_proxima['lider 2']}</p>
                <p><b>📏 Distância:</b> {int(mais_proxima['distancia_km'])} km</p>
            </div>
            """, unsafe_allow_html=True)

            # --- Botões centralizados ---
            st.markdown(f"""
            <div style='display:flex; justify-content:center; gap:10px; margin-top:15px; flex-wrap:wrap;'>
                <a href="{waze_link}" target="_blank" class="custom-btn">🚗 Abrir no Waze</a>
                <a href="{maps_link}" target="_blank" class="custom-btn">🌍 Abrir no Maps</a>
                <a href="{uber_link}" target="_blank" class="custom-btn">🚖 Chamar Uber</a>
                <a href="{nove_link}" target="_blank" class="custom-btn">🚕 Chamar 99</a>
            </div>
            <style>
            .custom-btn {{
                background-color:#FFD700;
                color:black;
                font-weight:bold;
                padding:12px 25px;
                border-radius:12px;
                text-decoration:none;
                transition: all 0.3s ease-in-out;
            }}
            .custom-btn:hover {{
                background-color:#FFC300;
                color:black;
                box-shadow: 0 0 15px #FFD700;
            }}
            </style>
            """, unsafe_allow_html=True)

            # --- Criar mapa ---
            mapa = folium.Map(location=[lat, lon], zoom_start=13, tiles="cartodb dark_matter")

            # Marcador do usuário
            folium.Marker(
                [lat, lon],
                popup="📍 Você está aqui",
                icon=folium.Icon(color="blue", icon="user")
            ).add_to(mapa)

            # --- Marcadores ---
            for idx, row in celulas.iterrows():
                waze_link = f"https://waze.com/ul?ll={row['lat']},{row['lon']}&navigate=yes"
                maps_link = f"https://www.google.com/maps?q={row['lat']},{row['lon']}"
                popup_text = f"""
                <b>📍 {row['nome']}</b><br>
                {row['endereco']}<br>
                📅 {row['dia']} às {row['horario']}<br>
                👤 {row['lider 1']}<br><br>
                <a href="{waze_link}" target="_blank">🚗 Abrir no Waze</a><br>
                <a href="{maps_link}" target="_blank">🌍 Abrir no Maps</a>
                """

                if row["nome"] == mais_proxima["nome"]:
                    html = f"""
                    <div style="animation: blink 1s infinite; font-size: 22px; color: #B8860B; font-weight:bold;">
                    📍 {row['nome']}
                    </div>
                    <style>
                    @keyframes blink {{
                      0% {{ opacity: 1; }}
                      50% {{ opacity: 0; }}
                      100% {{ opacity: 1; }}
                    }}
                    </style>
                    """
                    folium.Marker(
                        [row["lat"], row["lon"]],
                        icon=folium.DivIcon(html=html),
                        popup=folium.Popup(popup_text, max_width=300)
                    ).add_to(mapa)
                else:
                    folium.Marker(
                        [row["lat"], row["lon"]],
                        popup=folium.Popup(popup_text, max_width=300),
                        icon=folium.Icon(color="green", icon="home")
                    ).add_to(mapa)

            # --- Renderizar mapa ---
            st_folium(mapa, width=600, height=400)
