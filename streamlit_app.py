import streamlit as st
import pandas as pd

st.set_page_config(page_title="Payroll Builder", layout="wide")

st.title("📊 Payroll Builder")

st.write("Upload your attendance Excel sheet and calculate salaries automatically.")

uploaded_file = st.file_uploader("Upload Attendance File", type=["xlsx"])

shift_start = st.time_input("Shift Start", value=pd.to_datetime("09:00").time())
shift_end = st.time_input("Shift End", value=pd.to_datetime("17:00").time())
hourly_rate = st.number_input("Hourly Rate", min_value=0.0, value=50.0)
ot_rate = st.number_input("Overtime Rate", min_value=0.0, value=75.0)

if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)
    st.write("### Preview Attendance Data", df.head())

    # تحويل الأعمدة لتوقيت
    df['From'] = pd.to_datetime(df['From'])
    df['To'] = pd.to_datetime(df['To'])

    shift_start_dt = pd.to_datetime(df['From'].dt.date.astype(str) + " " + shift_start.strftime("%H:%M"))
    shift_end_dt = pd.to_datetime(df['To'].dt.date.astype(str) + " " + shift_end.strftime("%H:%M"))

    df['Work Hours'] = (df['To'] - df['From']).dt.total_seconds() / 3600

    df['Regular Hours'] = ((df['To'].clip(upper=shift_end_dt) - df['From'].clip(lower=shift_start_dt)).dt.total_seconds() / 3600).clip(lower=0)
    df['Overtime Hours'] = df['Work Hours'] - df['Regular Hours']

    df['Regular Pay'] = df['Regular Hours'] * hourly_rate
    df['Overtime Pay'] = df['Overtime Hours'] * ot_rate
    df['Total Pay'] = df['Regular Pay'] + df['Overtime Pay']

    st.write("### Payroll Results", df)

    output_path = "payroll_output.xlsx"
    df.to_excel(output_path, index=False)

    with open(output_path, "rb") as f:
        st.download_button("Download Payroll Excel", f, file_name="payroll_output.xlsx")
