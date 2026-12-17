import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Barangay Health Records Dashboard", page_icon="🏥", layout="wide")
st.title("Barangay Health Records Analysis Dashboard")
st.caption("La Fortuna, Veruela, Agusan del Sur | Descriptive analysis")

REQUIRED = ["Date", "Sex", "Age", "Barangay", "Health_Concern", "Service_Type", "Status"]
DATA_PATH = Path(__file__).parent / "data" / "sample_health_records.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

def clean_data(data):
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    data = data[REQUIRED].copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Age"] = pd.to_numeric(data["Age"], errors="coerce")
    for col in ["Sex", "Barangay", "Health_Concern", "Service_Type", "Status"]:
        data[col] = data[col].astype("string").str.strip()
    data = data.dropna(subset=["Date", "Age", "Health_Concern"])
    data = data[data["Age"].between(0, 120)].drop_duplicates()
    data["Month"] = data["Date"].dt.to_period("M").astype(str)
    bins = [-1, 4, 12, 17, 29, 59, 120]
    labels = ["0–4", "5–12", "13–17", "18–29", "30–59", "60+"]
    data["Age_Group"] = pd.cut(data["Age"], bins=bins, labels=labels)
    return data

try:
    df = clean_data(load_data())
except Exception as exc:
    st.error(f"Unable to load the bundled dataset: {exc}")
    st.info("Check that data/sample_health_records.csv exists in the GitHub repository and contains the required columns.")
    st.stop()

st.info("Dashboard data loads automatically. No CSV upload is required. The bundled dataset is synthetic demonstration data, not official barangay health records.")

with st.sidebar:
    st.header("Dashboard filters")
    barangays = sorted(df["Barangay"].dropna().astype(str).unique().tolist())
    selected_barangays = st.multiselect("Barangay", barangays, default=barangays)
    concerns = sorted(df["Health_Concern"].dropna().astype(str).unique().tolist())
    selected_concerns = st.multiselect("Health concern", concerns, default=concerns)
    min_date, max_date = df["Date"].min().date(), df["Date"].max().date()
    date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

filtered = df[df["Barangay"].astype(str).isin(selected_barangays) & df["Health_Concern"].astype(str).isin(selected_concerns)].copy()
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[filtered["Date"].dt.date.between(date_range[0], date_range[1])]
if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total records", f"{len(filtered):,}")
c2.metric("Average age", f"{filtered['Age'].mean():.1f} years")
c3.metric("Unique health concerns", filtered["Health_Concern"].nunique())
c4.metric("Barangays covered", filtered["Barangay"].nunique())

left,right = st.columns(2)
with left:
    counts = filtered["Health_Concern"].value_counts().rename_axis("Health Concern").reset_index(name="Records")
    st.plotly_chart(px.bar(counts.sort_values("Records"), x="Records", y="Health Concern", orientation="h", title="Records by health concern", text="Records"), use_container_width=True)
with right:
    counts = filtered["Service_Type"].value_counts().rename_axis("Service Type").reset_index(name="Records")
    st.plotly_chart(px.pie(counts, names="Service Type", values="Records", title="Distribution by service type", hole=.35), use_container_width=True)

left,right = st.columns(2)
with left:
    monthly = filtered.groupby("Month").size().reset_index(name="Records").sort_values("Month")
    st.plotly_chart(px.line(monthly, x="Month", y="Records", markers=True, title="Monthly health record trend"), use_container_width=True)
with right:
    age = filtered["Age_Group"].value_counts().sort_index().rename_axis("Age Group").reset_index(name="Records")
    st.plotly_chart(px.bar(age, x="Age Group", y="Records", title="Records by age group", text="Records"), use_container_width=True)

left,right = st.columns(2)
with left:
    sex = filtered["Sex"].value_counts().rename_axis("Sex").reset_index(name="Records")
    st.plotly_chart(px.bar(sex, x="Sex", y="Records", title="Records by sex", text="Records"), use_container_width=True)
with right:
    status = filtered["Status"].value_counts().rename_axis("Status").reset_index(name="Records")
    st.plotly_chart(px.bar(status, x="Status", y="Records", title="Record status distribution", text="Records"), use_container_width=True)

st.subheader("Health records table")
display_df = filtered.drop(columns=["Month","Age_Group"])
st.dataframe(display_df, use_container_width=True, hide_index=True)
st.download_button("Download records as CSV", display_df.to_csv(index=False).encode("utf-8"),
                   "health_records.csv", "text/csv")
st.caption("Record counts describe entries in the supplied dataset and do not by themselves measure disease prevalence. Use authorized, de-identified records only.")
