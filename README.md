# EasyPark | Smart EV Charging

**MBA product concept evolved into a runnable reservation prototype**

EasyPark demonstrates how an EV driver could find a suitable charger and reserve a charging window before arriving.

```mermaid
flowchart LR
 A[Choose city &amp; connector] --> B[Choose time window]
 B --> C[Check local availability]
 C --> D[Reserve simulated slot]
 D --> E[Demo confirmation code]
 E --> F[Time-window check-in]
 D --> G[Cancel &amp; release]
```

## Working prototype

- Three deliberately fictional stations in Ranchi and Bengaluru.
- City and connector filters, selectable time and 30–120 minute reservation duration.
- Local SQLite persistence; transactional overlap checking prevents conflicting reservations on the same charger.
- Booking reference, displayed practice code (not a real OTP), in-window demo check-in and cancellation.
- Sample rate and indicative maximum energy cost; no actual payment, energy measurement, location, messages or live charger access.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

All stations and prices are fictional. Reservations are stored in ignored `runtime/bookings.sqlite3`. Do not use this prototype to plan actual charging stops or collect payments.

## Tests

```bash
python -m unittest test_booking test_easypark_app -v
```

Verified on 23 December 2026: both automated tests passed, including overlap rejection, adjacent-window acceptance, distinct-station availability, cancellation, wrong/out-of-window check-in rejection and successful in-window check-in. Streamlit AppTest verified reserve/cancel; the live local browser also reserved and cancelled a fictional slot.

## Files

- `app.py` — interactive Streamlit interface
- `booking.py` — slot validation, transactional booking and check-in logic
- `test_booking.py`, `test_easypark_app.py` — automated tests
- [Original 20-slide MBA concept deck](easy%20park.pptx) — product vision and proposed customer journey

## Roadmap

Real station operator APIs, availability updates, payments, verified access codes, authentication, routing, reliability and accessibility testing. These integrations are **not** implemented. Original presentation market/savings claims are historical illustrative research and require independent verification.

**Portfolio:** Abhishek Vishal • MBA (AI for Business Strategy) • [GitHub profile](https://github.com/abhishekvishal81-tech)
