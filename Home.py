import yaml
import base64
import streamlit as st
from yaml import SafeLoader
import streamlit_authenticator as stauth

from pages.helper import db_queries

# Initialise DB once at startup
db_queries.create_db()

if "login_status" not in st.session_state:
    st.session_state["login_status"] = False

try:
    with open("login_config.yml") as file:
        config = yaml.load(file, Loader=SafeLoader)
except FileNotFoundError:
    st.error("Configuration file 'login_config.yml' not found")
    st.stop()

authenticator = stauth.Authenticate(
    config["credentials"],
    config["cookie"]["name"],
    config["cookie"]["key"],
    config["cookie"]["expiry_days"],
)

# ── Custom login page styling ─────────────────────────────────────────────────
if not st.session_state.get("authentication_status"):
    st.markdown(
        """
        <style>
        /* Hide default Streamlit header on login page */
        [data-testid="stHeader"] { background: transparent; }

        /* Login card wrapper */
        .login-card {
            max-width: 420px;
            margin: 0 auto;
            padding: 2.5rem 2rem;
            border-radius: 16px;
            background: #ffffff;
            box-shadow: 0 4px 24px rgba(0,0,0,0.10);
        }

        /* Banner */
        .login-banner {
            text-align: center;
            padding: 2rem 0 1.5rem 0;
        }
        .login-banner h1 {
            font-size: 1.8rem;
            font-weight: 700;
            color: #1a237e;
            margin-bottom: 0.25rem;
        }
        .login-banner .tagline {
            font-size: 0.95rem;
            color: #546e7a;
            margin-top: 0;
        }
        .login-banner .badge {
            display: inline-block;
            background: #e3f2fd;
            color: #1565c0;
            border-radius: 20px;
            padding: 4px 14px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-top: 0.5rem;
            letter-spacing: 0.5px;
        }

        /* Style all text inputs inside the form */
        div[data-testid="stTextInput"] input {
            border-radius: 8px !important;
            border: 1.5px solid #cfd8dc !important;
            padding: 10px 14px !important;
            font-size: 0.97rem !important;
        }
        div[data-testid="stTextInput"] input:focus {
            border-color: #1565c0 !important;
            box-shadow: 0 0 0 2px rgba(21,101,192,0.15) !important;
        }

        /* Style the submit button */
        div[data-testid="stForm"] button[kind="primaryFormSubmit"],
        div[data-testid="stForm"] button[type="submit"] {
            background-color: #1565c0 !important;
            color: white !important;
            border-radius: 8px !important;
            width: 100% !important;
            padding: 0.6rem !important;
            font-size: 1rem !important;
            font-weight: 600 !important;
            border: none !important;
        }
        div[data-testid="stForm"] button[kind="primaryFormSubmit"]:hover,
        div[data-testid="stForm"] button[type="submit"]:hover {
            background-color: #0d47a1 !important;
        }
        </style>

        <div class="login-banner">
            <h1>Missing Person Identification System</h1>
            <p class="tagline">Officer &amp; Admin Portal — Secure Login</p>
            <span class="badge">AI-Powered Facial Recognition</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Perform login — updates session state authentication_status
authenticator.login(location="main")

# ── Post-login dashboard ──────────────────────────────────────────────────────
if st.session_state.get("authentication_status"):
    authenticator.logout("Logout", "sidebar")

    st.session_state["login_status"] = True
    user_info = config["credentials"]["usernames"][st.session_state["username"]]
    st.session_state["user"] = st.session_state["username"]

    role = user_info.get("role", "Officer")
    st.session_state["role"] = role

    role_colour = "#e74c3c" if role.lower() == "admin" else "#27ae60"
    role_badge = (
        f'<span style="background:{role_colour}; color:white; padding:3px 10px; '
        f'border-radius:12px; font-size:13px; font-weight:600">{role}</span>'
    )

    st.write(
        f'<p style="color:grey; text-align:left; font-size:45px">{user_info["name"]}</p>',
        unsafe_allow_html=True,
    )

    st.write(
        f'<p style="color:grey; text-align:left; font-size:20px">'
        f'{user_info["area"]}, {user_info["city"]}&nbsp;&nbsp;{role_badge}</p>',
        unsafe_allow_html=True,
    )

    st.write("---")

    found_cases = db_queries.get_registered_cases_count(st.session_state["user"], "F")
    non_found_cases = db_queries.get_registered_cases_count(st.session_state["user"], "NF")

    found_col, not_found_col = st.columns(2)
    found_col.metric("Found Cases Count", value=len(found_cases))
    not_found_col.metric("Not Found Cases Count", value=len(non_found_cases))

    st.write("---")

    # ── Cases map ─────────────────────────────────────────────────────────────
    st.subheader("Cases by City")

    try:
        import folium
        from streamlit_folium import st_folium

        CITY_COORDS = {
            "Islamabad": (33.6844, 73.0479),
            "Lahore": (31.5204, 74.3587),
            "Karachi": (24.8607, 67.0011),
            "Rawalpindi": (33.5651, 73.0169),
            "Faisalabad": (31.4504, 73.1350),
            "Multan": (30.1575, 71.5249),
            "Peshawar": (34.0151, 71.5249),
            "Quetta": (30.1798, 66.9750),
            "Sialkot": (32.4945, 74.5229),
            "Gujranwala": (32.1877, 74.1945),
            "Hyderabad": (25.3960, 68.3578),
            "Bahawalpur": (29.3544, 71.6911),
            "Sargodha": (32.0740, 72.6861),
            "Sukkur": (27.7052, 68.8574),
            "Abbottabad": (34.1688, 73.2215),
            "Mardan": (34.1986, 72.0404),
            "Larkana": (27.5570, 68.2028),
            "Sheikhupura": (31.7167, 73.9850),
            "Jhang": (31.2681, 72.3181),
            "Sahiwal": (30.6682, 73.1114),
            "Okara": (30.8081, 73.4458),
            "Wah Cantt": (33.7715, 72.7511),
            "Mingora": (34.7717, 72.3602),
            "Mirpur": (33.1484, 73.7518),
            "Muzaffarabad": (34.3700, 73.4711),
            "Unknown": (30.3753, 69.3451),
        }

        counts = db_queries.get_case_counts_by_city()

        if not counts:
            st.info("No cases with city data yet. Add a city when registering cases.")
        else:
            m = folium.Map(
                location=[30.3753, 69.3451], zoom_start=5, tiles="CartoDB positron"
            )

            for city, data in counts.items():
                total = data["found"] + data["not_found"]
                coords = CITY_COORDS.get(city)
                if coords is None:
                    for key, val in CITY_COORDS.items():
                        if key.lower() == city.lower():
                            coords = val
                            break
                if coords is None:
                    continue

                color = "#e74c3c" if data["not_found"] > 0 else "#27ae60"
                tooltip = (
                    f"<b>{city}</b><br>"
                    f"Total: {total} &nbsp;|&nbsp; "
                    f"Not Found: {data['not_found']} &nbsp;|&nbsp; "
                    f"Found: {data['found']}"
                )
                folium.CircleMarker(
                    location=coords,
                    radius=max(8, min(40, total * 5)),
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.6,
                    tooltip=folium.Tooltip(tooltip),
                ).add_to(m)

            st_folium(m, width="100%", height=420, returned_objects=[])

            st.markdown(
                '<span style="color:#e74c3c;">●</span> Has unresolved cases &nbsp;&nbsp;'
                '<span style="color:#27ae60;">●</span> All resolved &nbsp;&nbsp;'
                "Circle size = number of cases",
                unsafe_allow_html=True,
            )

    except ImportError:
        st.info("Install `folium` and `streamlit-folium` to enable the map.")

elif st.session_state.get("authentication_status") == False:
    st.error("❌ Username or password is incorrect. Please try again.")
elif st.session_state.get("authentication_status") is None:
    st.session_state["login_status"] = False
