import json
import os
from datetime import date, timedelta

import pandas as pd
import streamlit as st

DATA_FILE = "subscriptions.json"

st.set_page_config(page_title="Subscription Reminder", page_icon="🔔")


# ---------- Storage ----------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def next_renewal(start, cycle):
    """Move the date forward until it is today or later."""
    d = date.fromisoformat(start)
    step = {"Weekly": 7, "Monthly": 30, "Yearly": 365}[cycle]
    while d < date.today():
        d += timedelta(days=step)
    return d


if "subs" not in st.session_state:
    st.session_state.subs = load_data()

# ---------- UI ----------
st.title("🔔 Subscription Reminder")

# Sidebar: add new subscription
with st.sidebar:
    st.header("➕ Add Subscription")
    name = st.text_input("Name (Netflix, Spotify...)")
    amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
    cycle = st.selectbox("Billing cycle", ["Monthly", "Yearly", "Weekly"])
    start = st.date_input("Next / last billing date", value=date.today())
    if st.button("Add", use_container_width=True):
        if name.strip():
            st.session_state.subs.append(
                {"name": name.strip(), "amount": amount,
                 "cycle": cycle, "start": start.isoformat()}
            )
            save_data(st.session_state.subs)
            st.success(f"{name} added!")
            st.rerun()
        else:
            st.error("Please enter a name")

    st.divider()
    remind_days = st.slider("Remind me before (days)", 1, 15, 3)

subs = st.session_state.subs

if not subs:
    st.info("No subscriptions yet. Add one from the sidebar.")
    st.stop()

rows = []
for i, s in enumerate(subs):
    nxt = next_renewal(s["start"], s["cycle"])
    rows.append({
        "id": i,
        "Name": s["name"],
        "Amount (₹)": s["amount"],
        "Cycle": s["cycle"],
        "Next Renewal": nxt,
        "Days Left": (nxt - date.today()).days,
    })
df = pd.DataFrame(rows).sort_values("Days Left")

# Reminders
st.subheader("⏰ Reminders")
due = df[df["Days Left"] <= remind_days]
if due.empty:
    st.success(f"No renewals in the next {remind_days} days 🎉")
else:
    for _, r in due.iterrows():
        when = "TODAY" if r["Days Left"] == 0 else f"in {r['Days Left']} day(s)"
        st.warning(f"**{r['Name']}** renews {when} — ₹{r['Amount (₹)']:.0f}")

# Summary
monthly = sum(
    r["Amount (₹)"] * {"Weekly": 4.33, "Monthly": 1, "Yearly": 1 / 12}[r["Cycle"]]
    for _, r in df.iterrows()
)
c1, c2 = st.columns(2)
c1.metric("Total subscriptions", len(df))
c2.metric("Approx. monthly cost", f"₹{monthly:.0f}")

# All subscriptions
st.subheader("📋 All Subscriptions")
st.dataframe(df.drop(columns="id"), use_container_width=True, hide_index=True)

# Delete
st.subheader("🗑️ Remove")
to_delete = st.selectbox("Select subscription", df["Name"].tolist())
if st.button("Delete"):
    idx = int(df[df["Name"] == to_delete].iloc[0]["id"])
    st.session_state.subs.pop(idx)
    save_data(st.session_state.subs)
    st.rerun()