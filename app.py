import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Barangay Health Records Dashboard", page_icon="🏥", layout="wide")

st.title("Barangay Health Records Analysis Dashboard")
st.caption("La Fortuna, Veruela, Agusan del Sur | Descriptive analysis")

REQUIRED = ["Date", "Sex", "Age", "Barangay", "Health_Concern", "Service_Type", "Status"]
SAMPLE_PATH = Path(__file__).parent / "data" / "sample_health_records.csv"

@st.cache_data
def load_sample():
    return pd.read_csv(SAMPLE_PATH)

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

with st.sidebar:
    st.header("Data source")
    uploaded = st.file_uploader("Upload barangay health records CSV", type=["csv"])
    st.caption("Expected columns: " + ", ".join(REQUIRED))
    st.divider()
    st.caption("If no file is uploaded, the bundled synthetic sample dataset is displayed.")

try:
    if uploaded is not None:
        raw = pd.read_csv(uploaded)
        source_label = "Uploaded CSV"
    else:
        raw = load_sample()
        source_label = "Synthetic sample dataset"
    df = clean_data(raw)
except Exception as exc:
    st.error(f"Unable to load the dataset: {exc}")
    st.info("Check that your CSV contains all required columns and uses the expected column names.")
    st.stop()

st.info(f"Current data source: **{source_label}**. The included sample is synthetic and is not official barangay health data.")

with st.sidebar:
    st.header("Filters")
    barangays = sorted(df["Barangay"].dropna().astype(str).unique().tolist())
    selected_barangays = st.multiselect("Barangay", barangays, default=barangays)
    concerns = sorted(df["Health_Concern"].dropna().astype(str).unique().tolist())
    selected_concerns = st.multiselect("Health concern", concerns, default=concerns)
    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()
    date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

filtered = df[df["Barangay"].astype(str).isin(selected_barangays) & df["Health_Concern"].astype(str).isin(selected_concerns)].copy()
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[filtered["Date"].dt.date.between(date_range[0], date_range[1])]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total records", f"{len(filtered):,}")
c2.metric("Average age", f"{filtered['Age'].mean():.1f} years")
c3.metric("Unique health concerns", filtered["Health_Concern"].nunique())
c4.metric("Barangays covered", filtered["Barangay"].nunique())

st.subheader("Health records overview")
left, right = st.columns(2)
with left:
    concern_counts = filtered["Health_Concern"].value_counts().rename_axis("Health Concern").reset_index(name="Records")
    fig = px.bar(concern_counts.sort_values("Records"), x="Records", y="Health Concern",
                 orientation="h", title="Records by health concern", text="Records")
    st.plotly_chart(fig, use_container_width=True)
with right:
    service_counts = filtered["Service_Type"].value_counts().rename_axis("Service Type").reset_index(name="Records")
    fig = px.pie(service_counts, names="Service Type", values="Records", title="Distribution by service type", hole=0.35)
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    monthly = filtered.groupby("Month").size().reset_index(name="Records").sort_values("Month")
    fig = px.line(monthly, x="Month", y="Records", markers=True, title="Monthly health record trend")
    st.plotly_chart(fig, use_container_width=True)
with right:
    age_counts = filtered["Age_Group"].value_counts().sort_index().rename_axis("Age Group").reset_index(name="Records")
    fig = px.bar(age_counts, x="Age Group", y="Records", title="Records by age group", text="Records")
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    sex_counts = filtered["Sex"].value_counts(dropna=False).rename_axis("Sex").reset_index(name="Records")
    fig = px.bar(sex_counts, x="Sex", y="Records", title="Records by sex", text="Records")
    st.plotly_chart(fig, use_container_width=True)
with right:
    status_counts = filtered["Status"].value_counts(dropna=False).rename_axis("Status").reset_index(name="Records")
    fig = px.bar(status_counts, x="Status", y="Records", title="Record status distribution", text="Records")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Filtered health records")
display_df = filtered.drop(columns=["Month", "Age_Group"])
st.dataframe(display_df, use_container_width=True, hide_index=True)

csv = display_df.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered records as CSV", data=csv,
                   file_name="filtered_health_records.csv", mime="text/csv")

st.caption("Research note: record counts describe entries in the supplied dataset; they do not by themselves measure disease prevalence. Use authorized, de-identified records only. Never upload patient names, exact addresses, phone numbers, or other identifying information.")
