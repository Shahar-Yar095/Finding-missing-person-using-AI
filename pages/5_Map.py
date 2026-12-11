import streamlit as st

from pages.helper import db_queries

st.set_page_config(page_title="Cases Map")

if "login_status" not in st.session_state:
    st.write("You don't have access to this page")

elif st.session_state["login_status"]:
    st.title("Cases by City — Pakistan Map")

    try:
        import folium
        from streamlit_folium import st_folium
    except ImportError:
        st.error(
            "❌ Map dependencies not installed. Run: `pip install folium streamlit-folium`"
        )
        st.stop()

    # Approximate lat/lon for major Pakistani cities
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
        st.info(
            "No cases with city data registered yet. Add a city when registering cases."
        )
        st.stop()

    # Build map centered on Pakistan
    m = folium.Map(location=[30.3753, 69.3451], zoom_start=5, tiles="CartoDB positron")

    placed = 0
    skipped = []
    for city, data in counts.items():
        total = data["found"] + data["not_found"]
        coords = CITY_COORDS.get(city)
        if coords is None:
            # Try case-insensitive lookup
            city_lower = city.lower()
            for key, val in CITY_COORDS.items():
                if key.lower() == city_lower:
                    coords = val
                    break
        if coords is None:
            skipped.append(city)
            continue

        radius = max(8, min(40, total * 5))
        color = "#e74c3c" if data["not_found"] > 0 else "#27ae60"
        tooltip = (
            f"<b>{city}</b><br>"
            f"Total: {total}<br>"
            f"Not Found: {data['not_found']}<br>"
            f"Found: {data['found']}"
        )
        folium.CircleMarker(
            location=coords,
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.6,
            tooltip=folium.Tooltip(tooltip),
        ).add_to(m)
        placed += 1

    st_folium(m, width=900, height=550)

    # Legend
    st.markdown(
        """
        <div style="font-size:0.85rem; color:#555; margin-top:8px;">
        <span style="color:#e74c3c;">●</span> Has unresolved cases &nbsp;&nbsp;
        <span style="color:#27ae60;">●</span> All cases resolved &nbsp;&nbsp;
        Circle size = number of cases
        </div>
        """,
        unsafe_allow_html=True,
    )

    if skipped:
        st.caption(f"Cities without map coordinates (not shown): {', '.join(skipped)}")

    # Summary table
    st.write("---")
    st.subheader("City Summary")
    rows = [
        {
            "City": city,
            "Total": d["found"] + d["not_found"],
            "Found": d["found"],
            "Not Found": d["not_found"],
        }
        for city, d in counts.items()
    ]
    import pandas as pd

    df = pd.DataFrame(rows).sort_values("Total", ascending=False).reset_index(drop=True)
    st.dataframe(df, use_container_width=True)

else:
    st.write("You don't have access to this page")
