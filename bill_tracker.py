"""Pure helpers for storing and summarising monthly JPS bills."""
from __future__ import annotations
from datetime import date, datetime
from typing import Any, Iterable
import pandas as pd

def _as_date(value: Any, field_name: str) -> date:
    if isinstance(value, datetime): return value.date()
    if isinstance(value, date): return value
    if isinstance(value, str):
        try: return date.fromisoformat(value)
        except ValueError as exc: raise ValueError(f"{field_name} must be a valid date") from exc
    raise ValueError(f"{field_name} must be a date")

def make_bill_record(month: Any, amount: Any, kwh: Any, due_date: Any | None = None, paid: bool = False, notes: str = "") -> dict[str, Any]:
    bill_month = _as_date(month, "Billing month").replace(day=1)
    try: bill_amount, bill_kwh = float(amount), float(kwh)
    except (TypeError, ValueError) as exc: raise ValueError("Amount and kWh used must be numbers") from exc
    if bill_amount < 0: raise ValueError("Bill amount cannot be negative")
    if bill_kwh < 0: raise ValueError("Energy usage cannot be negative")
    normalised_due_date = None if due_date in (None, "") else _as_date(due_date, "Due date").isoformat()
    return {"month": bill_month.isoformat(), "amount": round(bill_amount, 2), "kwh": round(bill_kwh, 2), "due_date": normalised_due_date, "paid": bool(paid), "notes": str(notes or "").strip()}

def upsert_bill(records: Iterable[dict[str, Any]], bill: dict[str, Any]) -> list[dict[str, Any]]:
    clean_bill = make_bill_record(**bill)
    result = [dict(record) for record in records]
    existing_index = next((i for i, record in enumerate(result) if str(record.get("month", ""))[:7] == clean_bill["month"][:7]), None)
    if existing_index is None: result.append(clean_bill)
    else: result[existing_index] = clean_bill
    return sorted(result, key=lambda record: record["month"], reverse=True)

def bill_dataframe(records: Iterable[dict[str, Any]]) -> pd.DataFrame:
    frame = pd.DataFrame(list(records), columns=["month", "amount", "kwh", "due_date", "paid", "notes"])
    if frame.empty: return frame
    frame["month"] = pd.to_datetime(frame["month"]).dt.strftime("%B %Y")
    frame["amount"] = frame["amount"].map(lambda value: f"J${value:,.2f}")
    frame["kwh"] = frame["kwh"].map(lambda value: f"{value:,.2f}")
    frame["paid"] = frame["paid"].map(lambda value: "Paid" if value else "Unpaid")
    frame.columns = ["Billing month", "Bill amount", "Energy used (kWh)", "Due date", "Status", "Notes"]
    return frame

def bill_summary(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(records, key=lambda record: record["month"])
    if not ordered: return {"total": 0.0, "average": 0.0, "latest": None, "change": None}
    latest, previous = ordered[-1], ordered[-2] if len(ordered) > 1 else None
    return {"total": round(sum(float(r["amount"]) for r in ordered), 2), "average": round(sum(float(r["amount"]) for r in ordered) / len(ordered), 2), "latest": latest, "change": round(float(latest["amount"]) - float(previous["amount"]), 2) if previous else None}
