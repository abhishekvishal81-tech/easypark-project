"""Local simulated EV slot reservation. No real station, charging or payment."""
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sqlite3
import secrets

IST=timezone(timedelta(hours=5,minutes=30))
STATIONS={
 "DEMO-RNC-1": {"name":"Demo Ranchi Central", "city":"Ranchi", "charger":"CCS2", "kw":30, "rate":18},
 "DEMO-RNC-2": {"name":"Demo Ranchi South", "city":"Ranchi", "charger":"Type 2 AC", "kw":7.4, "rate":12},
 "DEMO-BLR-1": {"name":"Demo Bengaluru North", "city":"Bengaluru", "charger":"CCS2", "kw":60, "rate":20},
}
@contextmanager
def database(path):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(p,timeout=10)
    conn.row_factory=sqlite3.Row
    try:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS bookings (id TEXT PRIMARY KEY, station TEXT, start TEXT, end TEXT, duration INTEGER, status TEXT, demo_code TEXT)")
            yield conn
    finally: conn.close()

def window(start, duration, now=None):
    if start.tzinfo is None: raise ValueError("Select a timezone-aware start.")
    start=start.astimezone(IST)
    now=(now or datetime.now(IST)).astimezone(IST)
    if duration not in (30,60,90,120): raise ValueError("Choose a supported duration.")
    if start < now.replace(second=0,microsecond=0): raise ValueError("Choose a current or future start.")
    if start > now+timedelta(days=7): raise ValueError("Only the next 7 days are available.")
    return start.isoformat(timespec="minutes"),(start+timedelta(minutes=duration)).isoformat(timespec="minutes")

def available(path, station, start, duration, now=None):
    if station not in STATIONS: raise ValueError("Unknown simulated station.")
    lo,hi=window(start,duration,now)
    with database(path) as conn:
        return conn.execute("SELECT 1 FROM bookings WHERE station=? AND status IN ('Reserved','Checked in') AND start<? AND end>? LIMIT 1",(station,hi,lo)).fetchone() is None

def reserve(path,station,start,duration,now=None):
    if station not in STATIONS: raise ValueError("Unknown simulated station.")
    lo,hi=window(start,duration,now)
    with database(path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        overlap=conn.execute("SELECT 1 FROM bookings WHERE station=? AND status IN ('Reserved','Checked in') AND start<? AND end>? LIMIT 1",(station,hi,lo)).fetchone()
        if overlap: raise ValueError("Slot already reserved; choose another time.")
        ref="EP-"+secrets.token_hex(4).upper()
        code=str(secrets.randbelow(900000)+100000)
        conn.execute("INSERT INTO bookings VALUES (?,?,?,?,?,?,?)",(ref,station,lo,hi,duration,"Reserved",code))
        return ref,code

def bookings(path):
    with database(path) as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM bookings ORDER BY start DESC")]

def cancel(path,ref):
    with database(path) as conn:
        changed=conn.execute("UPDATE bookings SET status='Cancelled' WHERE id=? AND status='Reserved'",(ref,)).rowcount
        if not changed: raise ValueError("Only pending reservations may be cancelled.")

def check_in(path,ref,code,now=None):
    now=(now or datetime.now(IST)).astimezone(IST).isoformat(timespec="minutes")
    with database(path) as conn:
        row=conn.execute("SELECT * FROM bookings WHERE id=?",(ref,)).fetchone()
        if not row or row["status"]!="Reserved": raise ValueError("No pending reservation.")
        if not secrets.compare_digest(str(code),row["demo_code"]): raise ValueError("Incorrect demo code.")
        if not row["start"]<=now<row["end"]: raise ValueError("Check in during the reserved time window.")
        changed=conn.execute("UPDATE bookings SET status='Checked in' WHERE id=? AND status='Reserved'",(ref,)).rowcount
        if not changed: raise ValueError("Reservation changed; refresh and try again.")
