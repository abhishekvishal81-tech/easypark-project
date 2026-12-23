from datetime import datetime,timedelta
from pathlib import Path
import os
import streamlit as st
from booking import IST, STATIONS, reserve, available, bookings, cancel, check_in

st.set_page_config(page_title="EasyPark EV Charging",page_icon="⚡",layout="wide")
st.title("⚡ EasyPark | Smart EV Charging")
st.caption("MBA product prototype • Search → Reserve → Confirm → Check in")
st.warning("Simulation only: stations, pricing and codes are fictional. No payments, real charger access, GPS tracking or messages.")
path=Path(os.environ.get("EASYPARK_DATA_DIR",str(Path(__file__).parent/"runtime")))/"bookings.sqlite3"
now=datetime.now(IST)
next_slot=now.replace(second=0,microsecond=0)+timedelta(minutes=(15-now.minute%15))
if 'reservation_message' in st.session_state:
    st.success(st.session_state.pop('reservation_message'))
st.subheader("Find a charging slot")
a,b,c=st.columns(3)
with a: city=st.selectbox("City",sorted({x["city"] for x in STATIONS.values()}))
with b: charger=st.selectbox("Connector",["Any","CCS2","Type 2 AC"])
with c: duration=st.selectbox("Duration (minutes)",[30,60,90,120],index=1)
c1,c2=st.columns(2)
with c1: day=st.date_input("Charging date (IST)",value=next_slot.date(),min_value=now.date(),max_value=now.date()+timedelta(days=7))
with c2: time=st.time_input("Start time (IST)",value=next_slot.time().replace(second=0,microsecond=0),step=900)
start=datetime.combine(day,time,tzinfo=IST)
stations=[(k,v) for k,v in STATIONS.items() if v["city"]==city and (charger=="Any" or v["charger"]==charger)]
if not stations: st.info("No matching simulated stations.")
for code,station in stations:
    with st.container(border=True):
        st.markdown(f"### {station['name']}")
        a,b,c=st.columns(3)
        a.metric("Connector",station["charger"]);b.metric("Max power",f"{station['kw']} kW")
        c.metric("Illustrative rate",f"₹{station['rate']}/kWh")
        try:
            free=available(path,code,start,duration)
            kwh=station['kw']*duration/60
            st.caption(f"At rated power: up to {kwh:.1f} kWh, indicative maximum ₹{kwh*station['rate']:,.0f}. Actual energy and cost are not measured.")
            if st.button("Reserve demo slot",key=code,disabled=not free,type="primary"):
                try:
                    ref,token=reserve(path,code,start,duration)
                    st.session_state['reservation_message']=f"Simulation reserved: {ref}. Local demo check-in code: {token}. No payment taken."
                    st.rerun()
                except ValueError as exc: st.error(str(exc))
            if not free: st.warning("Unavailable: overlapping reservation")
        except ValueError as exc: st.error(str(exc))
st.divider()
st.subheader("Demo reservations")
rows=bookings(path)
if not rows: st.info("No reservations yet. Reserve a simulated slot above.")
for row in rows:
    with st.container(border=True):
        st.markdown(f"**{row['id']} · {STATIONS[row['station']]['name']} · {row['status']}**")
        st.caption(f"{row['start'].replace('T',' ')} to {row['end'].replace('T',' ')} (IST)")
        if row["status"]=="Reserved":
            st.caption(f"Displayed demo code (not a real OTP): {row['demo_code']}")
            c1,c2=st.columns(2)
            with c1:
                if st.button("Cancel",key="cancel_"+row["id"]):
                    try: cancel(path,row["id"]); st.rerun()
                    except ValueError as e: st.error(str(e))
            with c2:
                entered=st.text_input("Demo check-in code",key="code_"+row["id"],max_chars=6)
                if st.button("Check in",key="arrive_"+row["id"]):
                    try: check_in(path,row["id"],entered);st.rerun()
                    except ValueError as e: st.error(str(e))
st.caption("Reservation overlap protection uses a local SQLite transaction. No live station data or production authentication.")
