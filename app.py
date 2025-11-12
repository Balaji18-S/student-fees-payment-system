# app.py — Student Fee mini UI (Streamlit)
import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date

# ---- EDIT THIS ----
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Ranju@2006",  # <- change this
    "database": "db"
}
# -------------------

@st.cache_resource
def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def fetch_df(query, params=None):
    con = get_conn()
    cur = con.cursor()
    cur.execute(query, params or ())
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    cur.close()
    return pd.DataFrame(rows, columns=cols)

def execute(query, params=None):
    con = get_conn()
    cur = con.cursor()
    cur.execute(query, params or ())
    con.commit()
    cur.close()

st.set_page_config(page_title="Student Fee UI", page_icon="💳", layout="centered")
st.title("💳 Student Fee Management — Mini UI")

tab1, tab2, tab3 = st.tabs(["👩‍🎓 Students", "💵 Payments", "📄 Report (Join)"])

with tab1:
    st.subheader("Add Student")
    with st.form("add_student"):
        name = st.text_input("Name")
        dept = st.text_input("Department")
        email = st.text_input("Email")
        submitted = st.form_submit_button("Add Student")
        if submitted:
            if not name or not dept or not email:
                st.error("Please fill all fields.")
            else:
                try:
                    execute(
                        "INSERT INTO students (name, department, email) VALUES (%s, %s, %s)",
                        (name, dept, email)
                    )
                    st.success(f"Student '{name}' added.")
                except Exception as e:
                    st.error(f"Error: {e}")

    st.divider()
    st.subheader("Students Table")
    try:
        df_students = fetch_df("SELECT * FROM students ORDER BY student_id")
        st.dataframe(df_students, use_container_width=True)
    except Exception as e:
        st.error(f"Error loading students: {e}")

with tab2:
    st.subheader("Add Payment")
    # Load students for dropdown
    try:
        df_s = fetch_df("SELECT student_id, name FROM students ORDER BY name")
        if df_s.empty:
            st.info("No students yet. Add a student first in the Students tab.")
        else:
            with st.form("add_payment"):
                selected = st.selectbox(
                    "Student", df_s.apply(lambda r: f"{r['student_id']} — {r['name']}", axis=1)
                )
                student_id = int(selected.split(" — ")[0])
                amount = st.number_input("Amount", min_value=0, step=100)
                pdate = st.date_input("Payment Date", value=date.today())
                submit_pay = st.form_submit_button("Add Payment")
                if submit_pay:
                    try:
                        execute(
                            "INSERT INTO fee_payments (student_id, amount, payment_date) VALUES (%s, %s, %s)",
                            (student_id, int(amount), pdate.strftime("%Y-%m-%d"))
                        )
                        st.success("Payment added.")
                    except Exception as e:
                        st.error(f"Error: {e}")
    except Exception as e:
        st.error(f"Error loading students: {e}")

    st.divider()
    st.subheader("Payments Table")
    try:
        df_pay = fetch_df("SELECT * FROM fee_payments ORDER BY payment_id DESC")
        st.dataframe(df_pay, use_container_width=True)
    except Exception as e:
        st.error(f"Error loading payments: {e}")

with tab3:
    st.subheader("Joined Report")
    try:
        df_report = fetch_df("""
            SELECT s.student_id, s.name, s.department,
                   f.amount, f.payment_date
            FROM students s
            JOIN fee_payments f ON s.student_id = f.student_id
            ORDER BY f.payment_date DESC
        """)
        st.dataframe(df_report, use_container_width=True)
    except Exception as e:
        st.error(f"Error loading report: {e}")
