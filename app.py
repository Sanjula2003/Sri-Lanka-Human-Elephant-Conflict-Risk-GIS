import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import joblib

st.set_page_config(
    page_title="Sri Lanka Human-Elephant Conflict GIS",
    page_icon="🐘",
    layout="wide"
)

df = pd.read_csv("data/elephant_conflict_risk.csv")
df["date"] = pd.to_datetime(df["date"])

model = joblib.load("models/elephant_conflict_model.pkl")
label_encoders = joblib.load("models/label_encoders.pkl")

st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: white;
}

button[data-baseweb="tab"] {
    background-color: #111827 !important;
    color: white !important;
    border-radius: 20px !important;
    border: 1px solid #374151 !important;
    margin: 3px !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #2563eb !important;
    color: white !important;
    border: 1px solid #60a5fa !important;
}

.kpi-card {
    background: #111827;
    padding: 22px;
    border-radius: 15px;
    min-height: 150px;
    border: 1px solid #1f2937;
    overflow-wrap: break-word;
}

.kpi-card h4 {
    color: #9ca3af;
}

.kpi-card h2 {
    font-size: 30px;
}

.stButton > button,
.stDownloadButton > button {
    background-color: #1f2937 !important;
    color: white !important;
    border: 1px solid #374151 !important;
    border-radius: 8px !important;
    padding: 10px 18px !important;
    font-weight: 600 !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #2563eb !important;
    border: 1px solid #2563eb !important;
}

div[data-testid="stAlert"] {
    background-color: #0f172a;
    color: white;
    border: 1px solid #1e40af;
}

@media (max-width: 768px) {
    section[data-testid="stSidebar"] {
        width: 230px !important;
        min-width: 230px !important;
        max-width: 230px !important;
    }

    section[data-testid="stSidebar"] * {
        font-size: 13px !important;
    }

    .kpi-card {
        margin-bottom: 16px !important;
        padding: 18px !important;
        border-radius: 14px !important;
    }

    .kpi-card h2 {
        font-size: 26px !important;
    }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="
    background: linear-gradient(135deg, #111827, #1f2937);
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #374151;
">
<h1 style='color:white; margin-bottom:5px;'>
    🐘 Sri Lanka Human–Elephant Conflict Risk Intelligence System
</h1>

<p style='color:#cbd5e1; font-size:17px;'>
    AI-ready GIS intelligence dashboard for monitoring elephant conflict hotspots,
    high-risk villages, crop damage patterns, and wildlife conflict risk zones across Sri Lanka.
</p>

<p style='color:#9ca3af; font-size:14px;'>
    Developed by Sanjula Bandara | Data Science Undergraduate
</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# Sidebar
st.sidebar.markdown("## 🐘 Conflict Risk Filters")
st.sidebar.markdown("Use these filters to analyze wildlife conflict patterns.")
st.sidebar.markdown("---")

selected_risk = st.sidebar.pills(
    "Risk Level",
    options=list(df["risk_level"].unique()),
    default=list(df["risk_level"].unique()),
    selection_mode="multi"
)

selected_season = st.sidebar.pills(
    "Season",
    options=list(df["season"].unique()),
    default=list(df["season"].unique()),
    selection_mode="multi"
)

filtered_df = df[
    (df["risk_level"].isin(selected_risk)) &
    (df["season"].isin(selected_season))
]

if filtered_df.empty:
    st.warning("No records available for the selected filters.")
    st.stop()

# KPIs
total_regions = len(filtered_df)
high_risk_regions = len(filtered_df[filtered_df["risk_level"] == "High"])
avg_sightings = round(filtered_df["elephant_sightings"].mean(), 2)

highest_conflict_district = filtered_df.sort_values(
    "previous_conflicts",
    ascending=False
).iloc[0]["district"]

k1, k2, k3, k4 = st.columns(4, gap="medium")

with k1:
    st.markdown(f"""
    <div class='kpi-card'>
        <h4>Total Regions</h4>
        <h2 style='color:white'>{total_regions}</h2>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class='kpi-card'>
        <h4>High Risk Regions</h4>
        <h2 style='color:#ef4444'>{high_risk_regions}</h2>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class='kpi-card'>
        <h4>Average Sightings</h4>
        <h2 style='color:#38bdf8'>{avg_sightings}</h2>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class='kpi-card'>
        <h4>Highest Conflict Zone</h4>
        <h2 style='color:#facc15'>{highest_conflict_district}</h2>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# Map and sightings chart
left_col, right_col = st.columns([1.2, 1])

with left_col:
    st.subheader("🗺️ Human–Elephant Conflict GIS Map")

    m = folium.Map(
        location=[7.8731, 80.7718],
        zoom_start=7,
        tiles="CartoDB dark_matter"
    )

    risk_colors = {
        "High": "red",
        "Medium": "orange",
        "Low": "green"
    }

    for _, row in filtered_df.iterrows():
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=max(row["elephant_sightings"] / 2, 5),
            popup=f"""
            <b>{row['district']}</b><br>
            Season: {row['season']}<br>
            Elephant Sightings: {row['elephant_sightings']}<br>
            Crop Damage Reports: {row['crop_damage_reports']}<br>
            Water Source Distance: {row['water_source_distance_km']} km<br>
            Forest Cover: {row['forest_cover_percent']}%<br>
            Previous Conflicts: {row['previous_conflicts']}<br>
            Risk Level: {row['risk_level']}
            """,
            tooltip=row["district"],
            color=risk_colors[row["risk_level"]],
            fill=True,
            fill_opacity=0.75
        ).add_to(m)

    st_folium(m, use_container_width=True, height=500)

with right_col:
    st.subheader("📊 Elephant Sightings by District")

    fig_sightings = px.bar(
        filtered_df.sort_values("elephant_sightings", ascending=True),
        x="elephant_sightings",
        y="district",
        orientation="h",
        text="elephant_sightings",
        title="Elephant Sightings Distribution"
    )

    fig_sightings.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1220",
        plot_bgcolor="#0b1220",
        font=dict(color="white"),
        xaxis=dict(gridcolor="#374151"),
        yaxis=dict(gridcolor="#374151")
    )

    st.plotly_chart(fig_sightings, use_container_width=True)

# Risk distribution
st.subheader("🚨 Conflict Risk Distribution")

risk_chart = filtered_df["risk_level"].value_counts().reset_index()
risk_chart.columns = ["risk_level", "count"]

fig_pie = px.pie(
    risk_chart,
    names="risk_level",
    values="count",
    hole=0.45,
    title="Human–Elephant Conflict Risk Distribution"
)

fig_pie.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0b1220",
    plot_bgcolor="#0b1220",
    font=dict(color="white"),
    legend=dict(
        font=dict(color="white"),
        bgcolor="rgba(0,0,0,0)"
    )
)

fig_pie.update_traces(
    textfont_color="white",
    marker=dict(line=dict(color="#0b1220", width=2))
)

st.plotly_chart(fig_pie, use_container_width=True)

# Wildlife conflict intelligence
st.subheader("🚨 District Wildlife Conflict Intelligence")

risk_table = (
    filtered_df.groupby("district")
    .agg(
        avg_sightings=("elephant_sightings", "mean"),
        crop_damage=("crop_damage_reports", "sum"),
        avg_water_distance=("water_source_distance_km", "mean"),
        avg_forest_cover=("forest_cover_percent", "mean"),
        previous_conflicts=("previous_conflicts", "sum")
    )
    .reset_index()
)

risk_table["risk_score"] = (
    risk_table["avg_sightings"] * 3 +
    risk_table["crop_damage"] * 2 +
    risk_table["previous_conflicts"] * 4 +
    risk_table["avg_forest_cover"] * 0.4 -
    risk_table["avg_water_distance"] * 1.5
)

risk_table = risk_table.sort_values("risk_score", ascending=False)

fig_risk = px.bar(
    risk_table,
    x="district",
    y="risk_score",
    color="risk_score",
    text=risk_table["risk_score"].round(2),
    title="District Human–Elephant Conflict Risk Score"
)

fig_risk.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0b1220",
    plot_bgcolor="#0b1220",
    font=dict(color="white"),
    xaxis=dict(gridcolor="#374151"),
    yaxis=dict(gridcolor="#374151")
)

st.plotly_chart(fig_risk, use_container_width=True)

# Emergency priority table
st.subheader("🚑 Emergency Conflict Priority Zones")

priority_table = risk_table[
    [
        "district",
        "avg_sightings",
        "crop_damage",
        "previous_conflicts",
        "avg_forest_cover",
        "risk_score"
    ]
].round(2).reset_index(drop=True)

def risk_color(value):
    if value >= 110:
        return "background-color:#7f1d1d;color:white;font-weight:bold;"
    elif value >= 85:
        return "background-color:#b91c1c;color:white;font-weight:bold;"
    elif value >= 60:
        return "background-color:#dc2626;color:white;font-weight:bold;"
    else:
        return "background-color:#1f2937;color:white;font-weight:bold;"

styled_table = (
    priority_table.style
    .hide(axis="index")
    .map(risk_color, subset=["risk_score"])
    .set_table_styles([
        {
            "selector": "thead th",
            "props": [
                ("background-color", "#1f2937"),
                ("color", "white"),
                ("border", "1px solid #374151"),
                ("font-size", "14px"),
                ("text-align", "center"),
                ("padding", "10px")
            ]
        },
        {
            "selector": "tbody td",
            "props": [
                ("background-color", "#111827"),
                ("color", "white"),
                ("border", "1px solid #374151"),
                ("font-size", "14px"),
                ("padding", "10px")
            ]
        }
    ])
)

st.markdown(styled_table.to_html(), unsafe_allow_html=True)

# Seasonal trend
st.subheader("📈 Seasonal Conflict Trend Analysis")

trend_chart = filtered_df.sort_values("date")

fig_trend = px.line(
    trend_chart,
    x="date",
    y="elephant_sightings",
    color="district",
    markers=True,
    title="Elephant Sightings Monitoring Trend"
)

fig_trend.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0b1220",
    plot_bgcolor="#0b1220",
    font=dict(color="white"),
    xaxis=dict(gridcolor="#374151"),
    yaxis=dict(gridcolor="#374151")
)

st.plotly_chart(fig_trend, use_container_width=True)

# Smart insight
st.subheader("🧠 AI Smart Wildlife Conflict Insight")

highest_risk = risk_table.iloc[0]

st.success(
    f"""
    🚨 {highest_risk['district']} is currently identified as the highest human–elephant conflict-risk district.

    • Average Elephant Sightings: {highest_risk['avg_sightings']:.2f}  
    • Crop Damage Reports: {highest_risk['crop_damage']:.2f}  
    • Previous Conflict Incidents: {highest_risk['previous_conflicts']:.2f}  
    • Average Forest Cover: {highest_risk['avg_forest_cover']:.2f}%  
    • Calculated Conflict Risk Score: {highest_risk['risk_score']:.2f}

    Recommendation:
    Prioritize early-warning systems, wildlife patrol planning, village awareness,
    and conflict mitigation activities in this district.
    """
)

# Download
st.subheader("⬇️ Download Processed Dataset")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Conflict Risk Dataset",
    data=csv,
    file_name="processed_sri_lanka_elephant_conflict_risk.csv",
    mime="text/csv"
)

st.markdown("---")

st.subheader("🐘 AI Human–Elephant Conflict Risk Prediction")

st.markdown(
    "Predict human–elephant conflict risk using Machine Learning and environmental risk factors."
)

col1, col2 = st.columns(2)

with col1:
    pred_district = st.selectbox("District", df["district"].unique())
    pred_season = st.selectbox("Season", df["season"].unique())

    pred_sightings = st.slider(
        "Elephant Sightings",
        0,
        30,
        10
    )

    pred_crop_damage = st.slider(
        "Crop Damage Reports",
        0,
        20,
        5
    )

with col2:
    pred_water_distance = st.slider(
        "Water Source Distance (km)",
        1.0,
        10.0,
        5.0
    )

    pred_forest_cover = st.slider(
        "Forest Cover (%)",
        10,
        80,
        40
    )

    pred_population = st.slider(
        "Human Population Density",
        50,
        500,
        150
    )

    pred_previous = st.slider(
        "Previous Conflicts",
        0,
        15,
        5
    )

if st.button("Predict Conflict Risk"):

    input_data = pd.DataFrame({
        "district": [
            label_encoders["district"].transform([pred_district])[0]
        ],
        "season": [
            label_encoders["season"].transform([pred_season])[0]
        ],
        "elephant_sightings": [pred_sightings],
        "crop_damage_reports": [pred_crop_damage],
        "water_source_distance_km": [pred_water_distance],
        "forest_cover_percent": [pred_forest_cover],
        "human_population_density": [pred_population],
        "previous_conflicts": [pred_previous]
    })

    prediction = model.predict(input_data)[0]

    risk_label = label_encoders["risk_level"].inverse_transform(
        [prediction]
    )[0]

    if risk_label == "High":
        st.error(f"🚨 Predicted Conflict Risk: {risk_label}")
    elif risk_label == "Medium":
        st.warning(f"⚠️ Predicted Conflict Risk: {risk_label}")
    else:
        st.success(f"✅ Predicted Conflict Risk: {risk_label}")

st.markdown("---")

st.markdown("""
<div style='text-align:center;color:gray'>
Developed by Sanjula Bandara | Sri Lanka 2026
</div>
""", unsafe_allow_html=True)