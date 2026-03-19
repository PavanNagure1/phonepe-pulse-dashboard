"""
PhonePe Pulse Data Loader
Clones the PhonePe/pulse GitHub repo and parses all JSON data into DataFrames.
"""

import os
import json
import subprocess
import pandas as pd
from pathlib import Path

PULSE_REPO = "https://github.com/PhonePe/pulse.git"
DATA_DIR = Path("pulse_data")


def clone_or_update_repo():
    """Clone PhonePe Pulse repo if not present, else pull latest (includes 2025 data)."""
    if not DATA_DIR.exists():
        print("Cloning PhonePe Pulse repository...")
        subprocess.run(["git", "clone", "--depth=1", PULSE_REPO, str(DATA_DIR)], check=True)
    else:
        print("Updating PhonePe Pulse repository...")
        subprocess.run(["git", "-C", str(DATA_DIR), "pull"], check=True)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _safe_int(val):
    """Safely convert a value to int, returning 0 on failure."""
    try:
        return int(val) if val is not None else 0
    except (ValueError, TypeError):
        return 0


def _safe_float(val):
    """Safely convert a value to float, returning 0.0 on failure."""
    try:
        return float(val) if val is not None else 0.0
    except (ValueError, TypeError):
        return 0.0


# ─── Aggregated Transactions ────────────────────────────────────────────────

def get_agg_transactions():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "transaction" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for item in data.get("data", {}).get("transactionData", []) or []:
                try:
                    pi = item.get("paymentInstruments", [{}])[0]
                    rows.append({
                        "year": year, "quarter": quarter,
                        "type": item.get("name", "Unknown"),
                        "count": _safe_int(pi.get("count", 0)),
                        "amount": _safe_float(pi.get("amount", 0)),
                    })
                except (IndexError, KeyError):
                    continue
    return pd.DataFrame(rows)


def get_agg_transactions_state():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "transaction" / "country" / "india" / "state"
    for state_dir in sorted(base.iterdir()):
        state = state_dir.name.replace("-", " ").title()
        for year_dir in sorted(state_dir.iterdir()):
            try:
                year = int(year_dir.name)
            except ValueError:
                continue
            for qfile in sorted(year_dir.glob("*.json")):
                quarter = int(qfile.stem)
                data = load_json(qfile)
                for item in data.get("data", {}).get("transactionData", []) or []:
                    try:
                        pi = item.get("paymentInstruments", [{}])[0]
                        rows.append({
                            "state": state, "year": year, "quarter": quarter,
                            "type": item.get("name", "Unknown"),
                            "count": _safe_int(pi.get("count", 0)),
                            "amount": _safe_float(pi.get("amount", 0)),
                        })
                    except (IndexError, KeyError):
                        continue
    return pd.DataFrame(rows)


# ─── Aggregated Users ────────────────────────────────────────────────────────

def get_agg_users():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "user" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            users = data.get("data", {}) or {}
            agg = users.get("aggregated", {}) or {}
            rows.append({
                "year": year, "quarter": quarter,
                "registered_users": _safe_int(agg.get("registeredUsers", 0)),
                "app_opens": _safe_int(agg.get("appOpens", 0)),
            })
    return pd.DataFrame(rows)


def get_agg_users_state():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "user" / "country" / "india" / "state"
    for state_dir in sorted(base.iterdir()):
        state = state_dir.name.replace("-", " ").title()
        for year_dir in sorted(state_dir.iterdir()):
            try:
                year = int(year_dir.name)
            except ValueError:
                continue
            for qfile in sorted(year_dir.glob("*.json")):
                quarter = int(qfile.stem)
                data = load_json(qfile)
                users = data.get("data", {}) or {}
                agg = users.get("aggregated", {}) or {}
                rows.append({
                    "state": state, "year": year, "quarter": quarter,
                    "registered_users": _safe_int(agg.get("registeredUsers", 0)),
                    "app_opens": _safe_int(agg.get("appOpens", 0)),
                })
    return pd.DataFrame(rows)


def get_device_brands():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "user" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for device in data.get("data", {}).get("usersByDevice", []) or []:
                rows.append({
                    "year": year, "quarter": quarter,
                    "brand": device.get("brand", "Unknown"),
                    "count": _safe_int(device.get("count", 0)),
                    "percentage": _safe_float(device.get("percentage", 0)),
                })
    return pd.DataFrame(rows)


# ─── Map Data ────────────────────────────────────────────────────────────────

def get_map_transactions():
    rows = []
    base = DATA_DIR / "data" / "map" / "transaction" / "hover" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for item in data.get("data", {}).get("hoverDataList", []) or []:
                try:
                    rows.append({
                        "year": year, "quarter": quarter,
                        "state": item["name"].replace("-", " ").title(),
                        "count": _safe_int(item["metric"][0]["count"]),
                        "amount": _safe_float(item["metric"][0]["amount"]),
                    })
                except (IndexError, KeyError):
                    continue
    return pd.DataFrame(rows)


def get_map_users():
    rows = []
    base = DATA_DIR / "data" / "map" / "user" / "hover" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for key, val in (data.get("data", {}).get("hoverData", {}) or {}).items():
                rows.append({
                    "year": year, "quarter": quarter,
                    "state": key.replace("-", " ").title(),
                    "registered_users": _safe_int(val.get("registeredUsers", 0)),
                    "app_opens": _safe_int(val.get("appOpens", 0)),
                })
    return pd.DataFrame(rows)


# ─── Top Data ────────────────────────────────────────────────────────────────

def get_top_transactions():
    rows = []
    base = DATA_DIR / "data" / "top" / "transaction" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for item in data.get("data", {}).get("states", []) or []:
                try:
                    rows.append({
                        "year": year, "quarter": quarter, "entity_type": "state",
                        "name": item["entityName"].replace("-", " ").title(),
                        "count": _safe_int(item["metric"]["count"]),
                        "amount": _safe_float(item["metric"]["amount"]),
                    })
                except KeyError:
                    continue
            for item in data.get("data", {}).get("districts", []) or []:
                try:
                    rows.append({
                        "year": year, "quarter": quarter, "entity_type": "district",
                        "name": item["entityName"].replace("-", " ").title(),
                        "count": _safe_int(item["metric"]["count"]),
                        "amount": _safe_float(item["metric"]["amount"]),
                    })
                except KeyError:
                    continue
    return pd.DataFrame(rows)


def get_top_users():
    rows = []
    base = DATA_DIR / "data" / "top" / "user" / "country" / "india"
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for item in data.get("data", {}).get("states", []) or []:
                try:
                    rows.append({
                        "year": year, "quarter": quarter, "entity_type": "state",
                        "name": item["name"].replace("-", " ").title(),
                        "registered_users": _safe_int(item["registeredUsers"]),
                    })
                except KeyError:
                    continue
            for item in data.get("data", {}).get("districts", []) or []:
                try:
                    rows.append({
                        "year": year, "quarter": quarter, "entity_type": "district",
                        "name": item["name"].replace("-", " ").title(),
                        "registered_users": _safe_int(item["registeredUsers"]),
                    })
                except KeyError:
                    continue
    return pd.DataFrame(rows)


# ─── Insurance ───────────────────────────────────────────────────────────────

def get_agg_insurance():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "insurance" / "country" / "india"
    if not base.exists():
        return pd.DataFrame()
    for year_dir in sorted(base.iterdir()):
        if year_dir.name == "state":
            continue
        try:
            year = int(year_dir.name)
        except ValueError:
            continue
        for qfile in sorted(year_dir.glob("*.json")):
            quarter = int(qfile.stem)
            data = load_json(qfile)
            for item in data.get("data", {}).get("transactionData", []) or []:
                try:
                    pi = item.get("paymentInstruments", [{}])[0]
                    rows.append({
                        "year": year, "quarter": quarter,
                        "type": item.get("name", "Unknown"),
                        "count": _safe_int(pi.get("count", 0)),
                        "amount": _safe_float(pi.get("amount", 0)),
                    })
                except (IndexError, KeyError):
                    continue
    return pd.DataFrame(rows)


def get_agg_insurance_state():
    rows = []
    base = DATA_DIR / "data" / "aggregated" / "insurance" / "country" / "india" / "state"
    if not base.exists():
        return pd.DataFrame()
    for state_dir in sorted(base.iterdir()):
        state = state_dir.name.replace("-", " ").title()
        for year_dir in sorted(state_dir.iterdir()):
            try:
                year = int(year_dir.name)
            except ValueError:
                continue
            for qfile in sorted(year_dir.glob("*.json")):
                quarter = int(qfile.stem)
                data = load_json(qfile)
                for item in data.get("data", {}).get("transactionData", []) or []:
                    try:
                        pi = item.get("paymentInstruments", [{}])[0]
                        rows.append({
                            "state": state, "year": year, "quarter": quarter,
                            "type": item.get("name", "Unknown"),
                            "count": _safe_int(pi.get("count", 0)),
                            "amount": _safe_float(pi.get("amount", 0)),
                        })
                    except (IndexError, KeyError):
                        continue
    return pd.DataFrame(rows)
