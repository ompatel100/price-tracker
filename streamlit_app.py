import sqlite3
import subprocess
import time
import io
from datetime import datetime
import pandas as pd
import streamlit as st
import plotly.graph_objs as go
from constants import DB_PATH

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def get_products_df():
    conn = get_connection()
    df = pd.read_sql("SELECT id, name, url, source, target_price FROM Products", conn)
    conn.close()
    return df

def add_product_to_db(name, url, source, target_price):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Products (name, url, source, target_price) VALUES (?, ?, ?, ?)",
        (name, url, source, target_price)
    )
    conn.commit()
    conn.close()

def remove_product_from_db(product_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM Products WHERE id = ?", (product_id,))
    cur.execute("DELETE FROM PriceHistory WHERE product_id = ?", (product_id,))
    conn.commit()
    conn.close()

def get_price_history_df(product_id):
    conn = get_connection()
    df = pd.read_sql(
        "SELECT id, product_id, date, price, source FROM PriceHistory WHERE product_id = ? ORDER BY datetime(date) ASC",
        conn, params=(product_id,)
    )
    conn.close()
    if not df.empty:
        df['date'] = pd.to_datetime(df['date'])
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
    return df

def get_latest_price(product_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT price FROM PriceHistory WHERE product_id = ? ORDER BY datetime(date) DESC LIMIT 1",
        (product_id,)
    ).fetchone()
    conn.close()
    return float(row[0]) if row else None

def get_previous_price(product_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT price FROM PriceHistory WHERE product_id = ? ORDER BY datetime(date) DESC LIMIT 2",
        (product_id,)
    ).fetchall()
    conn.close()
    if len(rows) == 2:
        return float(rows[1][0])
    return None

def run_scraper_process():
    try:
        proc = subprocess.run(
            ["python", "scraper_runner.py"],
            capture_output=True,
            text=True,
            timeout=600
        )
        return proc.returncode == 0, proc.stdout + "\n" + proc.stderr
    except subprocess.TimeoutExpired:
        return False, "Scraper timed out."

st.set_page_config(page_title="Price Tracker", layout="wide")
st.title("Personal Price Tracker")

st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Add Product", "Price History"])

st.sidebar.markdown("---")
st.sidebar.header("Update Prices Now")
if st.sidebar.button("Run Scraper"):
    with st.spinner("Running scraper..."):
        ok, output = run_scraper_process()
        if ok:
            st.success("Scraper completed successfully.")
        else:
            st.error("Scraper failed or timed out.")
        st.text_area("Scraper output", output, height=300)

st.sidebar.markdown("---")

if page == "Dashboard":
    st.header("Tracked Products")
    products_df = get_products_df()
    if products_df.empty:
        st.info("No products tracked yet.")
    else:
        for _, row in products_df.iterrows():
            pid = int(row["id"])
            name = row["name"] or "(no name)"
            url = row["url"]
            source = row["source"]
            target = row["target_price"]
            latest = get_latest_price(pid)
            previous = get_previous_price(pid)
            status = "—"
            if latest is not None and target is not None:
                status = "⚠️ Below Target" if latest <= target else "🔵 Above Target"
            elif latest is None:
                status = "No data yet"

            col1, col2, col3, col4 = st.columns([1.5,1,1,1])
            with col1:
                st.markdown(f"**{name}** — *{source}*")
                st.markdown(f"[Product Link]({url})", unsafe_allow_html=True)

                remove_key = f"remove_{pid}"
                if st.button("Remove product", key=remove_key):
                    remove_product_from_db(pid)
                    st.rerun()

            with col2:
                st.metric(label="Latest Price", value=f"₹{latest:,.0f}" if latest else "N/A")
            with col3:
                st.metric(label="Target Price", value=f"₹{target:,.0f}" if target else "N/A")
            with col4:
                st.markdown(f"**Status:** {status}")

            if latest is not None and previous is not None:
                pct = (previous - latest) / previous * 100
                if pct > 0:
                    st.warning(f"Price dropped {pct:.1f}% since last check")
                elif pct < 0:
                    st.info(f"Price increased {abs(pct):.1f}% since last check")

            st.markdown("---")

    st.subheader("Alerts")
    alerts = []
    for _, r in products_df.iterrows():
        pid = int(r["id"])
        latest = get_latest_price(pid)
        prev = get_previous_price(pid)
        tgt = r["target_price"]
        if latest is not None and prev is not None and latest < prev:
            alerts.append((r["name"] or "(no name)", latest, prev, "Dropped"))
        if tgt is not None and latest is not None and latest <= tgt:
            alerts.append((r["name"] or "(no name)", latest, tgt, "Reached target"))
    if alerts:
        for name, cur, other, reason in alerts:
            st.warning(f"{name} — {reason}: now ₹{cur:,.0f} (ref: ₹{other:,.0f})")
    else:
        st.write("No alerts.")

elif page == "Add Product":
    st.header("Add a product to track")
    with st.form("add_product_form"):
        name = st.text_input("Name")
        url = st.text_input("Product URL")
        source = st.selectbox("Source", ["Amazon", "Flipkart"])
        target_price = st.number_input("Target price (₹)", min_value=0.0, step=100.0)
        submitted = st.form_submit_button("Add product")
        if submitted:
            if not name:
                st.error("Please provide product name.")
            if not url:
                st.error("Please provide product URL.")
            if target_price == 0:
                st.error("Please provide target price.")
            else:
                add_product_to_db(name.strip(), url.strip(), source, float(target_price))
                st.success("Product added successfully.")

elif page == "Price History":
    st.header("Price History")
    products_df = get_products_df()
    if products_df.empty:
        st.info("No products available.")
    else:
        sel = st.selectbox("Select product", products_df["id"].tolist(), format_func=lambda x: products_df.loc[products_df["id"]==x, "name"].values[0])
        df_hist = get_price_history_df(sel)
        if df_hist.empty:
            st.warning("No price history yet. Run the scraper to collect data.")
        else:
            fig = go.Figure([go.Scatter(x=df_hist['date'], y=df_hist['price'], mode='lines+markers')])
            fig.update_layout(title="Price History", xaxis_title="Date", yaxis_title="Price (₹)")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df_hist[['date','price','source']].sort_values('date', ascending=False).reset_index(drop=True))