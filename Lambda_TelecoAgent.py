import json
import uuid
import random
import logging
import datetime
 
logger = logging.getLogger()
logger.setLevel(logging.INFO)
 
# ═══════════════════════════════════════════════════════════════
#  DUMMY DATA — Simulates real telecom backend databases
# ═══════════════════════════════════════════════════════════════
 
PLANS_DB = {
    "PLAN_BASIC_5G": {
        "plan_id": "PLAN_BASIC_5G",
        "name": "Basic 5G",
        "data_gb": 5,
        "voice_minutes": 200,
        "sms": 100,
        "price_usd": 9.99,
        "validity_days": 28,
        "speed_mbps": 50,
        "network": "5G",
        "features": ["5G access", "Data rollover (1GB)", "Wi-Fi calling"],
        "tier": "basic",
        "upgradable_to": ["PLAN_STD_5G", "PLAN_PRO_5G", "PLAN_UNLIMITED"],
    },
    "PLAN_STD_5G": {
        "plan_id": "PLAN_STD_5G",
        "name": "Standard 5G",
        "data_gb": 20,
        "voice_minutes": 600,
        "sms": 500,
        "price_usd": 24.99,
        "validity_days": 28,
        "speed_mbps": 150,
        "network": "5G",
        "features": ["5G access", "Data rollover (3GB)", "Wi-Fi calling", "International SMS (50/mo)", "Hotspot (5GB)"],
        "tier": "standard",
        "upgradable_to": ["PLAN_PRO_5G", "PLAN_UNLIMITED"],
        "downgradable_to": ["PLAN_BASIC_5G"],
    },
    "PLAN_PRO_5G": {
        "plan_id": "PLAN_PRO_5G",
        "name": "Pro 5G",
        "data_gb": 50,
        "voice_minutes": -1,  # unlimited
        "sms": -1,
        "price_usd": 44.99,
        "validity_days": 28,
        "speed_mbps": 400,
        "network": "5G",
        "features": ["5G Ultra access", "Unlimited calls & SMS", "Hotspot (15GB)", "International roaming (10 countries)", "Priority network"],
        "tier": "pro",
        "upgradable_to": ["PLAN_UNLIMITED"],
        "downgradable_to": ["PLAN_STD_5G", "PLAN_BASIC_5G"],
    },
    "PLAN_UNLIMITED": {
        "plan_id": "PLAN_UNLIMITED",
        "name": "Unlimited Max",
        "data_gb": -1,  # unlimited
        "voice_minutes": -1,
        "sms": -1,
        "price_usd": 69.99,
        "validity_days": 28,
        "speed_mbps": 1000,
        "network": "5G Ultra",
        "features": ["5G Ultra access", "Truly unlimited data", "Unlimited calls & SMS", "Hotspot (50GB)", "International roaming (30 countries)", "Priority network", "Streaming HD", "Cloud backup 100GB"],
        "tier": "unlimited",
        "downgradable_to": ["PLAN_PRO_5G", "PLAN_STD_5G", "PLAN_BASIC_5G"],
    },
    "PLAN_PREPAID_1G": {
        "plan_id": "PLAN_PREPAID_1G",
        "name": "Prepaid Starter",
        "data_gb": 1,
        "voice_minutes": 60,
        "sms": 50,
        "price_usd": 4.99,
        "validity_days": 14,
        "speed_mbps": 30,
        "network": "4G LTE",
        "features": ["4G LTE", "Basic data"],
        "tier": "prepaid",
        "upgradable_to": ["PLAN_BASIC_5G", "PLAN_STD_5G"],
    },
}
 
USERS_DB = {
    "+14155550101": {
        "phone": "+14155550101",
        "name": "Sarah Mitchell",
        "account_id": "ACC-100101",
        "email": "sarah.mitchell@email.com",
        "plan_id": "PLAN_STD_5G",
        "plan_start": "2026-03-25",
        "plan_expiry": "2026-05-22",
        "status": "active",
        "kyc_verified": True,
        "billing_cycle": "monthly",
        "outstanding_balance_usd": 0.00,
        "auto_pay": True,
        "sim_type": "eSIM",
        "device": "iPhone 15 Pro",
        "account_type": "postpaid",
        "loyalty_points": 1250,
        "join_date": "2022-08-14",
    },
    "+14155550202": {
        "phone": "+14155550202",
        "name": "James Okafor",
        "account_id": "ACC-100202",
        "email": "james.okafor@email.com",
        "plan_id": "PLAN_PRO_5G",
        "plan_start": "2026-04-01",
        "plan_expiry": "2026-04-29",
        "status": "active",
        "kyc_verified": True,
        "billing_cycle": "monthly",
        "outstanding_balance_usd": 44.99,
        "auto_pay": False,
        "sim_type": "Physical SIM",
        "device": "Samsung Galaxy S25",
        "account_type": "postpaid",
        "loyalty_points": 3780,
        "join_date": "2020-02-28",
    },
    "+14155550303": {
        "phone": "+14155550303",
        "name": "Priya Sharma",
        "account_id": "ACC-100303",
        "email": "priya.sharma@email.com",
        "plan_id": "PLAN_BASIC_5G",
        "plan_start": "2026-04-10",
        "plan_expiry": "2026-05-08",
        "status": "active",
        "kyc_verified": True,
        "billing_cycle": "monthly",
        "outstanding_balance_usd": 9.99,
        "auto_pay": True,
        "sim_type": "eSIM",
        "device": "Google Pixel 9",
        "account_type": "postpaid",
        "loyalty_points": 450,
        "join_date": "2024-01-05",
    },
    "+14155550404": {
        "phone": "+14155550404",
        "name": "Carlos Mendez",
        "account_id": "ACC-100404",
        "email": "carlos.mendez@email.com",
        "plan_id": "PLAN_UNLIMITED",
        "plan_start": "2026-04-05",
        "plan_expiry": "2026-05-03",
        "status": "active",
        "kyc_verified": True,
        "billing_cycle": "monthly",
        "outstanding_balance_usd": 0.00,
        "auto_pay": True,
        "sim_type": "eSIM",
        "device": "iPhone 16",
        "account_type": "postpaid",
        "loyalty_points": 6200,
        "join_date": "2019-06-11",
    },
    "+14155550505": {
        "phone": "+14155550505",
        "name": "Linda Tran",
        "account_id": "ACC-100505",
        "email": "linda.tran@email.com",
        "plan_id": "PLAN_PREPAID_1G",
        "plan_start": "2026-04-15",
        "plan_expiry": "2026-04-29",
        "status": "suspended",
        "kyc_verified": False,
        "billing_cycle": "prepaid",
        "outstanding_balance_usd": 4.99,
        "auto_pay": False,
        "sim_type": "Physical SIM",
        "device": "Unknown",
        "account_type": "prepaid",
        "loyalty_points": 0,
        "join_date": "2026-04-15",
    },
}
 
USAGE_DB = {
    "+14155550101": {
        "phone": "+14155550101",
        "billing_period": "2026-03-25 to 2026-05-22",
        "data": {
            "total_gb": 20.0,
            "used_gb": 13.6,
            "remaining_gb": 6.4,
            "rollover_gb": 2.1,
            "hotspot_used_gb": 1.8,
        },
        "voice": {"total_minutes": 600, "used_minutes": 342, "remaining_minutes": 258},
        "sms": {"total": 500, "used": 87, "remaining": 413},
        "last_updated": "2026-04-22T10:14:00Z",
        "overage_charges_usd": 0.00,
        "daily_avg_gb": 0.48,
        "peak_usage_day": "2026-04-18",
        "throttled": False,
    },
    "+14155550202": {
        "phone": "+14155550202",
        "billing_period": "2026-04-01 to 2026-04-29",
        "data": {
            "total_gb": 50.0,
            "used_gb": 48.7,
            "remaining_gb": 1.3,
            "rollover_gb": 0.0,
            "hotspot_used_gb": 12.4,
        },
        "voice": {"total_minutes": -1, "used_minutes": 1240, "remaining_minutes": -1},
        "sms": {"total": -1, "used": 342, "remaining": -1},
        "last_updated": "2026-04-22T10:14:00Z",
        "overage_charges_usd": 0.00,
        "daily_avg_gb": 2.21,
        "peak_usage_day": "2026-04-19",
        "throttled": False,
    },
    "+14155550303": {
        "phone": "+14155550303",
        "billing_period": "2026-04-10 to 2026-05-08",
        "data": {
            "total_gb": 5.0,
            "used_gb": 4.9,
            "remaining_gb": 0.1,
            "rollover_gb": 0.8,
            "hotspot_used_gb": 0.0,
        },
        "voice": {"total_minutes": 200, "used_minutes": 198, "remaining_minutes": 2},
        "sms": {"total": 100, "used": 99, "remaining": 1},
        "last_updated": "2026-04-22T10:14:00Z",
        "overage_charges_usd": 3.50,
        "daily_avg_gb": 0.39,
        "peak_usage_day": "2026-04-20",
        "throttled": True,
    },
    "+14155550404": {
        "phone": "+14155550404",
        "billing_period": "2026-04-05 to 2026-05-03",
        "data": {
            "total_gb": -1,
            "used_gb": 78.3,
            "remaining_gb": -1,
            "rollover_gb": 0.0,
            "hotspot_used_gb": 22.6,
        },
        "voice": {"total_minutes": -1, "used_minutes": 892, "remaining_minutes": -1},
        "sms": {"total": -1, "used": 213, "remaining": -1},
        "last_updated": "2026-04-22T10:14:00Z",
        "overage_charges_usd": 0.00,
        "daily_avg_gb": 4.34,
        "peak_usage_day": "2026-04-17",
        "throttled": False,
    },
    "+14155550505": {
        "phone": "+14155550505",
        "billing_period": "2026-04-15 to 2026-04-29",
        "data": {
            "total_gb": 1.0,
            "used_gb": 1.0,
            "remaining_gb": 0.0,
            "rollover_gb": 0.0,
            "hotspot_used_gb": 0.0,
        },
        "voice": {"total_minutes": 60, "used_minutes": 60, "remaining_minutes": 0},
        "sms": {"total": 50, "used": 50, "remaining": 0},
        "last_updated": "2026-04-22T10:14:00Z",
        "overage_charges_usd": 0.00,
        "daily_avg_gb": 0.14,
        "peak_usage_day": "2026-04-20",
        "throttled": True,
    },
}
 
TICKETS_DB = {
    "TKT-20240001": {
        "ticket_id": "TKT-20240001",
        "phone": "+14155550101",
        "type": "network_issue",
        "issue": "Slow internet speed despite full signal",
        "status": "resolved",
        "priority": "medium",
        "created_at": "2026-04-10T09:30:00Z",
        "updated_at": "2026-04-11T14:15:00Z",
        "resolved_at": "2026-04-11T14:15:00Z",
        "agent_notes": "Resolved by pushing network profile update. Speed restored to plan limits.",
        "satisfaction_score": 4,
    },
    "TKT-20240002": {
        "ticket_id": "TKT-20240002",
        "phone": "+14155550202",
        "type": "billing_dispute",
        "issue": "Charged twice for plan renewal in March",
        "status": "open",
        "priority": "high",
        "created_at": "2026-04-18T11:00:00Z",
        "updated_at": "2026-04-20T09:00:00Z",
        "resolved_at": None,
        "agent_notes": "Under investigation by billing team. Expected resolution: 3-5 business days.",
        "satisfaction_score": None,
    },
    "TKT-20240003": {
        "ticket_id": "TKT-20240003",
        "phone": "+14155550303",
        "type": "no_internet",
        "issue": "No mobile data connectivity since this morning",
        "status": "in_progress",
        "priority": "high",
        "created_at": "2026-04-22T07:45:00Z",
        "updated_at": "2026-04-22T08:30:00Z",
        "resolved_at": None,
        "agent_notes": "Network team dispatched. Possible tower maintenance in area. ETA: 2 hours.",
        "satisfaction_score": None,
    },
    "TKT-20240004": {
        "ticket_id": "TKT-20240004",
        "phone": "+14155550404",
        "type": "sim_issue",
        "issue": "eSIM not activating on new device",
        "status": "closed",
        "priority": "medium",
        "created_at": "2026-04-05T15:20:00Z",
        "updated_at": "2026-04-05T17:10:00Z",
        "resolved_at": "2026-04-05T17:10:00Z",
        "agent_notes": "eSIM re-provisioned remotely. Activation successful.",
        "satisfaction_score": 5,
    },
}
 
# Simulated network outage zones
OUTAGE_ZONES = {
    "94102": {"status": "outage", "type": "tower_maintenance", "eta_hours": 2, "affected_services": ["data", "voice"]},
    "94103": {"status": "partial", "type": "high_traffic", "eta_hours": 0.5, "affected_services": ["data"]},
    "10001": {"status": "clear", "type": None, "eta_hours": 0, "affected_services": []},
    "90210": {"status": "clear", "type": None, "eta_hours": 0, "affected_services": []},
}
 
TICKET_TYPES = ["no_internet", "slow_speed", "network_outage", "sim_issue", "billing_dispute", "plan_issue", "other"]
TICKET_PRIORITIES = {"no_internet": "high", "slow_speed": "medium", "network_outage": "high",
                     "sim_issue": "medium", "billing_dispute": "high", "plan_issue": "low", "other": "low"}
 
 
# ═══════════════════════════════════════════════════════════════
#  HELPER UTILITIES
# ═══════════════════════════════════════════════════════════════
 
def normalize_phone(raw: str) -> str | None:
    """Normalize phone number to E.164 format. Returns None if invalid."""
    if not raw:
        return None
    digits = "".join(c for c in str(raw) if c.isdigit())
    if len(digits) == 10:
        return f"+1{digits}"
    if len(digits) == 11 and digits.startswith("1"):
        return f"+{digits}"
    if len(digits) == 11 and not digits.startswith("1"):
        return f"+{digits}"
    if len(digits) >= 10:
        return f"+{digits}"
    return None
 
 
def extract_params(event: dict) -> dict:
    """Robustly extract parameters from all Bedrock Agent event formats."""
    params = {}
    raw = event.get("parameters", [])
    if isinstance(raw, list):
        for p in raw:
            if isinstance(p, dict):
                params[p.get("name", "")] = p.get("value", "")
    elif isinstance(raw, dict):
        params = raw
 
    body = event.get("requestBody", {})
    if body:
        for content in body.get("content", {}).values():
            for prop in content.get("properties", []):
                params[prop.get("name", "")] = prop.get("value", "")
    return params
 
 
def build_response(action_group: str, api_path: str, http_method: str,
                   http_status: int, body: dict) -> dict:
    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup": action_group,
            "apiPath": api_path,
            "httpMethod": http_method,
            "httpStatusCode": http_status,
            "responseBody": {
                "application/json": {
                    "body": json.dumps(body)
                }
            }
        }
    }
 
 
def fmt_data(gb: float | int) -> str:
    if gb == -1:
        return "Unlimited"
    return f"{gb:.1f} GB" if isinstance(gb, float) else f"{gb} GB"
 
 
def fmt_voice(mins: int) -> str:
    return "Unlimited" if mins == -1 else f"{mins} min"
 
 
# ═══════════════════════════════════════════════════════════════
#  ACTION GROUP HANDLERS
# ═══════════════════════════════════════════════════════════════
 
def get_plan(params: dict, ag: str, path: str, method: str) -> dict:
    """Returns the current plan for a phone number."""
    raw_phone = params.get("phone_number", "")
    phone = normalize_phone(raw_phone)
 
    if not phone:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "INVALID_PHONE",
            "message": f"Invalid phone number format: '{raw_phone}'. Please provide a 10 or 11-digit number."
        })
 
    user = USERS_DB.get(phone)
    if not user:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "USER_NOT_FOUND",
            "message": f"No account found for {phone}. Please verify the number or contact support."
        })
 
    if user["status"] == "suspended":
        return build_response(ag, path, method, 403, {
            "status": "error",
            "code": "ACCOUNT_SUSPENDED",
            "message": f"Account for {phone} is suspended. Please clear outstanding balance of ${user['outstanding_balance_usd']:.2f} to reactivate."
        })
 
    plan = PLANS_DB.get(user["plan_id"])
    if not plan:
        return build_response(ag, path, method, 500, {
            "status": "error",
            "code": "PLAN_DATA_ERROR",
            "message": "Plan data could not be retrieved. Please contact support."
        })
 
    today = datetime.date.today()
    expiry = datetime.date.fromisoformat(user["plan_expiry"])
    days_left = (expiry - today).days
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "phone": phone,
        "customer_name": user["name"],
        "account_id": user["account_id"],
        "current_plan": {
            "plan_id": plan["plan_id"],
            "name": plan["name"],
            "data": fmt_data(plan["data_gb"]),
            "voice": fmt_voice(plan["voice_minutes"]),
            "sms": "Unlimited" if plan["sms"] == -1 else str(plan["sms"]),
            "speed": f"{plan['speed_mbps']} Mbps",
            "network": plan["network"],
            "price_usd": plan["price_usd"],
            "validity_days": plan["validity_days"],
            "features": plan["features"],
            "tier": plan["tier"],
        },
        "plan_dates": {
            "start": user["plan_start"],
            "expiry": user["plan_expiry"],
            "days_remaining": max(0, days_left),
            "renewal_due": days_left <= 5,
        },
        "available_upgrades": plan.get("upgradable_to", []),
        "available_downgrades": plan.get("downgradable_to", []),
    })
 
 
def list_plans(params: dict, ag: str, path: str, method: str) -> dict:
    """Lists all available telecom plans with optional tier filter."""
    tier_filter = params.get("tier", "").strip().lower()
    current_plan_id = params.get("current_plan_id", "").strip()
 
    plans_list = []
    for plan_id, plan in PLANS_DB.items():
        if tier_filter and plan["tier"] != tier_filter:
            continue
        entry = {
            "plan_id": plan["plan_id"],
            "name": plan["name"],
            "data": fmt_data(plan["data_gb"]),
            "voice": fmt_voice(plan["voice_minutes"]),
            "sms": "Unlimited" if plan["sms"] == -1 else str(plan["sms"]),
            "speed": f"{plan['speed_mbps']} Mbps",
            "network": plan["network"],
            "price_usd": plan["price_usd"],
            "validity_days": plan["validity_days"],
            "features": plan["features"],
            "tier": plan["tier"],
            "is_current": plan_id == current_plan_id,
        }
        plans_list.append(entry)
 
    plans_list.sort(key=lambda x: x["price_usd"])
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "total_plans": len(plans_list),
        "filter_applied": tier_filter or "none",
        "plans": plans_list,
    })
 
 
def change_plan(params: dict, ag: str, path: str, method: str) -> dict:
    """Upgrades or downgrades a customer's plan with eligibility checks."""
    raw_phone = params.get("phone_number", "")
    new_plan_id = params.get("new_plan_id", "").strip()
    phone = normalize_phone(raw_phone)
 
    missing = []
    if not phone:
        missing.append("phone_number (valid 10-digit number)")
    if not new_plan_id:
        missing.append("new_plan_id")
 
    if missing:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "MISSING_PARAMETERS",
            "message": f"Missing required fields: {', '.join(missing)}."
        })
 
    user = USERS_DB.get(phone)
    if not user:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "USER_NOT_FOUND",
            "message": f"No account found for {phone}."
        })
 
    if user["status"] == "suspended":
        return build_response(ag, path, method, 403, {
            "status": "error",
            "code": "ACCOUNT_SUSPENDED",
            "message": "Account is suspended. Please settle outstanding dues before changing plans."
        })
 
    if new_plan_id not in PLANS_DB:
        valid_ids = list(PLANS_DB.keys())
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "PLAN_NOT_FOUND",
            "message": f"Plan '{new_plan_id}' does not exist. Valid plans: {', '.join(valid_ids)}."
        })
 
    current_plan_id = user["plan_id"]
    if current_plan_id == new_plan_id:
        plan = PLANS_DB[current_plan_id]
        return build_response(ag, path, method, 409, {
            "status": "error",
            "code": "SAME_PLAN",
            "message": f"You are already on the {plan['name']} plan. No changes made."
        })
 
    current_plan = PLANS_DB[current_plan_id]
    new_plan = PLANS_DB[new_plan_id]
 
    # Determine upgrade vs downgrade
    upgrades = current_plan.get("upgradable_to", [])
    downgrades = current_plan.get("downgradable_to", [])
 
    if new_plan_id in upgrades:
        change_type = "upgrade"
    elif new_plan_id in downgrades:
        change_type = "downgrade"
    else:
        return build_response(ag, path, method, 403, {
            "status": "error",
            "code": "CHANGE_NOT_ELIGIBLE",
            "message": (
                f"Cannot switch from {current_plan['name']} to {new_plan['name']}. "
                f"Eligible upgrades: {upgrades or 'none'}. "
                f"Eligible downgrades: {downgrades or 'none'}."
            )
        })
 
    # Check billing eligibility (no outstanding for upgrades)
    if change_type == "upgrade" and user["outstanding_balance_usd"] > 0:
        return build_response(ag, path, method, 402, {
            "status": "error",
            "code": "OUTSTANDING_BALANCE",
            "message": f"Please clear outstanding balance of ${user['outstanding_balance_usd']:.2f} before upgrading."
        })
 
    # Apply change (in-memory update)
    today = datetime.date.today()
    new_expiry = today + datetime.timedelta(days=new_plan["validity_days"])
    price_diff = new_plan["price_usd"] - current_plan["price_usd"]
 
    USERS_DB[phone]["plan_id"] = new_plan_id
    USERS_DB[phone]["plan_start"] = str(today)
    USERS_DB[phone]["plan_expiry"] = str(new_expiry)
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "change_type": change_type,
        "phone": phone,
        "customer_name": user["name"],
        "previous_plan": {
            "plan_id": current_plan_id,
            "name": current_plan["name"],
            "price_usd": current_plan["price_usd"],
        },
        "new_plan": {
            "plan_id": new_plan_id,
            "name": new_plan["name"],
            "data": fmt_data(new_plan["data_gb"]),
            "voice": fmt_voice(new_plan["voice_minutes"]),
            "price_usd": new_plan["price_usd"],
            "validity_days": new_plan["validity_days"],
            "features": new_plan["features"],
            "effective_date": str(today),
            "next_renewal": str(new_expiry),
        },
        "price_adjustment_usd": round(price_diff, 2),
        "adjustment_note": (
            f"${abs(price_diff):.2f} credit applied" if price_diff < 0
            else f"${price_diff:.2f} additional charge for pro-rata upgrade" if price_diff > 0
            else "No price change"
        ),
        "confirmation_id": f"CHG-{uuid.uuid4().hex[:8].upper()}",
    })
 
 
def check_usage(params: dict, ag: str, path: str, method: str) -> dict:
    """Returns data, voice, and SMS usage for current billing period."""
    raw_phone = params.get("phone_number", "")
    phone = normalize_phone(raw_phone)
 
    if not phone:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "INVALID_PHONE",
            "message": f"Invalid phone number: '{raw_phone}'."
        })
 
    user = USERS_DB.get(phone)
    if not user:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "USER_NOT_FOUND",
            "message": f"No account found for {phone}."
        })
 
    usage = USAGE_DB.get(phone)
    if not usage:
        return build_response(ag, path, method, 500, {
            "status": "error",
            "code": "USAGE_DATA_UNAVAILABLE",
            "message": "Usage data temporarily unavailable. Please try again in a few minutes."
        })
 
    plan = PLANS_DB[user["plan_id"]]
    data = usage["data"]
    voice = usage["voice"]
    sms = usage["sms"]
 
    # Build usage percentage
    data_pct = None if data["total_gb"] == -1 else round((data["used_gb"] / data["total_gb"]) * 100, 1)
    is_near_limit = data_pct is not None and data_pct >= 90
 
    alerts = []
    if usage["throttled"]:
        alerts.append("⚠️ Your data speed is currently throttled due to exceeding your plan limit.")
    if is_near_limit and not usage["throttled"]:
        alerts.append(f"⚠️ You've used {data_pct}% of your data. Consider upgrading to avoid throttling.")
    if data["remaining_gb"] == 0 and plan["data_gb"] != -1:
        alerts.append("🔴 Data exhausted. Only rollover data available.")
    if usage["overage_charges_usd"] > 0:
        alerts.append(f"💳 Overage charges: ${usage['overage_charges_usd']:.2f} this billing period.")
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "phone": phone,
        "customer_name": user["name"],
        "billing_period": usage["billing_period"],
        "last_updated": usage["last_updated"],
        "plan_name": plan["name"],
        "data_usage": {
            "total": fmt_data(data["total_gb"]),
            "used": fmt_data(data["used_gb"]),
            "remaining": fmt_data(data["remaining_gb"]),
            "rollover_available": fmt_data(data["rollover_gb"]),
            "hotspot_used": fmt_data(data["hotspot_used_gb"]),
            "usage_percent": f"{data_pct}%" if data_pct is not None else "N/A (Unlimited)",
            "throttled": usage["throttled"],
        },
        "voice_usage": {
            "total": fmt_voice(voice["total_minutes"]),
            "used": f"{voice['used_minutes']} min",
            "remaining": fmt_voice(voice["remaining_minutes"]),
        },
        "sms_usage": {
            "total": "Unlimited" if sms["total"] == -1 else str(sms["total"]),
            "used": str(sms["used"]),
            "remaining": "Unlimited" if sms["remaining"] == -1 else str(sms["remaining"]),
        },
        "overage_charges_usd": usage["overage_charges_usd"],
        "daily_average_data": f"{usage['daily_avg_gb']:.2f} GB",
        "peak_usage_day": usage["peak_usage_day"],
        "alerts": alerts,
    })
 
 
def troubleshoot(params: dict, ag: str, path: str, method: str) -> dict:
    """Diagnoses connectivity and network issues for a customer."""
    raw_phone = params.get("phone_number", "")
    issue_type = params.get("issue_type", "").strip().lower()
    area_code = params.get("area_code", "").strip()
    phone = normalize_phone(raw_phone)
 
    if not phone:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "INVALID_PHONE",
            "message": "Please provide a valid phone number."
        })
 
    valid_issues = ["no_internet", "slow_speed", "network_outage", "sim_issue", "call_drops", "other"]
    if issue_type and issue_type not in valid_issues:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "INVALID_ISSUE_TYPE",
            "message": f"Invalid issue type. Choose from: {', '.join(valid_issues)}."
        })
 
    user = USERS_DB.get(phone)
    if not user:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "USER_NOT_FOUND",
            "message": f"No account found for {phone}."
        })
 
    usage = USAGE_DB.get(phone, {})
    plan = PLANS_DB.get(user["plan_id"], {})
 
    diagnostics = []
    root_cause = "unknown"
    recommendations = []
    resolution_steps = []
    severity = "low"
    auto_fixable = False
 
    # Check area outage
    area_status = OUTAGE_ZONES.get(area_code, {})
    if area_status.get("status") == "outage":
        root_cause = "network_outage"
        severity = "high"
        diagnostics.append({
            "check": "Network Status",
            "result": "FAIL",
            "detail": f"Active {area_status['type'].replace('_', ' ')} in your area (ZIP: {area_code})"
        })
        recommendations.append(f"Network team is working on it. ETA: {area_status['eta_hours']} hour(s).")
        resolution_steps = ["Wait for network restoration.", "Connect to Wi-Fi if available.", "Enable Wi-Fi calling."]
    elif area_status.get("status") == "partial":
        root_cause = "high_traffic"
        severity = "medium"
        diagnostics.append({
            "check": "Network Status",
            "result": "DEGRADED",
            "detail": f"High traffic congestion in area (ZIP: {area_code})"
        })
        recommendations.append("Speeds should improve within 30 minutes.")
    else:
        diagnostics.append({"check": "Network Status", "result": "PASS", "detail": "Network clear in your area"})
 
    # Check account status
    if user["status"] == "suspended":
        root_cause = "account_suspended"
        severity = "high"
        diagnostics.append({
            "check": "Account Status",
            "result": "FAIL",
            "detail": f"Account suspended. Outstanding balance: ${user['outstanding_balance_usd']:.2f}"
        })
        resolution_steps.append("Pay outstanding balance to restore service.")
 
    # Check data exhaustion
    data_usage = usage.get("data", {})
    if data_usage.get("remaining_gb", 1) == 0 and plan.get("data_gb", -1) != -1:
        root_cause = "data_exhausted"
        severity = "high"
        diagnostics.append({
            "check": "Data Balance",
            "result": "FAIL",
            "detail": f"Data exhausted. Used {data_usage.get('used_gb', 0):.1f} GB of {plan.get('data_gb', 0)} GB"
        })
        recommendations.append("Upgrade plan or purchase a data add-on.")
        resolution_steps.append("Upgrade to a higher data plan immediately.")
    elif usage.get("throttled"):
        root_cause = "throttled"
        severity = "medium"
        auto_fixable = False
        diagnostics.append({
            "check": "Speed Status",
            "result": "THROTTLED",
            "detail": "Speed reduced due to high usage. Upgrade plan to restore full speed."
        })
    else:
        diagnostics.append({"check": "Data Balance", "result": "PASS", "detail": f"Remaining: {fmt_data(data_usage.get('remaining_gb', 0))}"})
 
    # Issue-specific diagnostics
    if issue_type == "no_internet" and root_cause == "unknown":
        root_cause = "possible_device_config"
        severity = "medium"
        auto_fixable = True
        resolution_steps = [
            "Toggle Airplane Mode ON → wait 15 seconds → OFF",
            "Restart your device completely",
            "Check APN settings: APN = 'telecom.net', Username: blank, Password: blank",
            "Remove and reinsert SIM (if physical)",
            "Reset network settings in device settings",
        ]
        recommendations.append("Try resolution steps. If issue persists after all steps, a technician ticket will be raised.")
 
    elif issue_type == "slow_speed" and root_cause not in ["data_exhausted", "throttled", "network_outage"]:
        root_cause = "signal_quality"
        severity = "low"
        auto_fixable = True
        resolution_steps = [
            "Move to a location with better signal (near window or open area)",
            "Toggle Airplane Mode OFF and ON",
            "Disable and re-enable mobile data",
            "Check background apps consuming data",
            "Try speed test: speedtest.net to confirm speeds",
        ]
 
    elif issue_type == "sim_issue":
        root_cause = "sim_provisioning"
        severity = "medium"
        auto_fixable = True
        resolution_steps = [
            "Restart device to refresh SIM connection",
            "For eSIM: Go to Settings → Mobile Data → Remove eSIM → Re-download",
            "For Physical SIM: Clean SIM contacts gently, reinsert",
            "Check device is unlocked for this network",
        ]
        recommendations.append("If eSIM fails after restart, request remote re-provisioning.")
 
    elif issue_type == "call_drops":
        root_cause = "signal_fluctuation"
        severity = "low"
        resolution_steps = [
            "Enable Wi-Fi calling in settings",
            "Check signal bars — if below 2 bars, move to better location",
            "Disable 5G (use 4G LTE) in areas with weak 5G coverage",
        ]
 
    # Default if no specific guidance
    if not resolution_steps:
        resolution_steps = [
            "Restart your device",
            "Toggle mobile data OFF and ON",
            "Contact support if issue persists",
        ]
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "phone": phone,
        "customer_name": user["name"],
        "issue_type": issue_type or "general",
        "root_cause": root_cause,
        "severity": severity,
        "auto_fixable": auto_fixable,
        "diagnostics": diagnostics,
        "resolution_steps": resolution_steps,
        "recommendations": recommendations,
        "create_ticket_suggested": not auto_fixable or severity == "high",
        "support_contact": {
            "phone": "1-800-TELECOM",
            "chat": "app.telecom.com/support",
            "email": "support@telecom.com",
        },
    })
 
 
def raise_ticket(params: dict, ag: str, path: str, method: str) -> dict:
    """Creates a new support ticket for a customer."""
    raw_phone = params.get("phone_number", "")
    issue_type = params.get("issue_type", "other").strip().lower()
    description = params.get("description", "").strip()
    phone = normalize_phone(raw_phone)
 
    missing = []
    if not phone:
        missing.append("phone_number")
    if not description:
        missing.append("description (brief description of your issue)")
 
    if missing:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "MISSING_PARAMETERS",
            "message": f"Please provide: {', '.join(missing)}."
        })
 
    if len(description) < 10:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "DESCRIPTION_TOO_SHORT",
            "message": "Please provide a more detailed description (at least 10 characters)."
        })
 
    user = USERS_DB.get(phone)
    if not user:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "USER_NOT_FOUND",
            "message": f"No account found for {phone}."
        })
 
    if issue_type not in TICKET_TYPES:
        issue_type = "other"
 
    # Check for duplicate open ticket of same type
    for tid, ticket in TICKETS_DB.items():
        if (ticket["phone"] == phone and
                ticket["type"] == issue_type and
                ticket["status"] in ["open", "in_progress"]):
            return build_response(ag, path, method, 409, {
                "status": "error",
                "code": "DUPLICATE_TICKET",
                "message": (
                    f"You already have an active {issue_type.replace('_', ' ')} ticket: "
                    f"{tid} (Status: {ticket['status']}). "
                    "Please track the existing ticket instead of creating a new one."
                )
            })
 
    now = datetime.datetime.utcnow()
    ticket_id = f"TKT-{now.strftime('%Y%m%d')}{random.randint(100, 999)}"
    priority = TICKET_PRIORITIES.get(issue_type, "low")
    eta_map = {"high": "4-8 hours", "medium": "24-48 hours", "low": "3-5 business days"}
 
    new_ticket = {
        "ticket_id": ticket_id,
        "phone": phone,
        "type": issue_type,
        "issue": description,
        "status": "open",
        "priority": priority,
        "created_at": now.isoformat() + "Z",
        "updated_at": now.isoformat() + "Z",
        "resolved_at": None,
        "agent_notes": "Ticket created. Assigned to support queue.",
        "satisfaction_score": None,
    }
    TICKETS_DB[ticket_id] = new_ticket
 
    return build_response(ag, path, method, 201, {
        "status": "success",
        "message": "Support ticket created successfully.",
        "ticket": {
            "ticket_id": ticket_id,
            "type": issue_type,
            "description": description,
            "priority": priority,
            "status": "open",
            "created_at": new_ticket["created_at"],
            "expected_resolution": eta_map.get(priority, "3-5 business days"),
        },
        "customer": {
            "name": user["name"],
            "phone": phone,
            "email": user["email"],
            "account_id": user["account_id"],
        },
        "next_steps": [
            f"Track your ticket at: app.telecom.com/tickets/{ticket_id}",
            "You will receive email updates at " + user["email"],
            "Our team will contact you within the resolution window.",
        ],
    })
 
 
def track_ticket(params: dict, ag: str, path: str, method: str) -> dict:
    """Tracks the status and history of an existing support ticket."""
    ticket_id = params.get("ticket_id", "").strip().upper()
    raw_phone = params.get("phone_number", "")
    phone = normalize_phone(raw_phone) if raw_phone else None
 
    if not ticket_id:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "MISSING_TICKET_ID",
            "message": "Please provide your ticket ID (format: TKT-XXXXXXXX)."
        })
 
    ticket = TICKETS_DB.get(ticket_id)
    if not ticket:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "TICKET_NOT_FOUND",
            "message": f"Ticket '{ticket_id}' not found. Please verify the ticket ID from your confirmation."
        })
 
    # Optional: verify phone matches ticket
    if phone and ticket["phone"] != phone:
        return build_response(ag, path, method, 403, {
            "status": "error",
            "code": "TICKET_ACCESS_DENIED",
            "message": "The phone number provided does not match this ticket. Please verify your details."
        })
 
    user = USERS_DB.get(ticket["phone"], {})
    status_msgs = {
        "open": "Ticket received and queued for assignment.",
        "in_progress": "A support agent is actively working on your ticket.",
        "resolved": "Issue has been resolved. Please verify and close if satisfied.",
        "closed": "Ticket is closed. Open a new ticket if issue recurs.",
    }
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "ticket_id": ticket_id,
        "ticket_status": ticket["status"],
        "status_message": status_msgs.get(ticket["status"], "Status unknown."),
        "details": {
            "type": ticket["type"].replace("_", " ").title(),
            "description": ticket["issue"],
            "priority": ticket["priority"],
            "created_at": ticket["created_at"],
            "last_updated": ticket["updated_at"],
            "resolved_at": ticket["resolved_at"],
            "agent_notes": ticket["agent_notes"],
        },
        "customer": {
            "name": user.get("name", "N/A"),
            "account_id": user.get("account_id", "N/A"),
        },
        "satisfaction_score": ticket["satisfaction_score"],
        "escalation_available": ticket["status"] in ["open", "in_progress"],
    })
 
 
def resolve_ticket(params: dict, ag: str, path: str, method: str) -> dict:
    """Marks a ticket as resolved by the customer."""
    ticket_id = params.get("ticket_id", "").strip().upper()
    raw_phone = params.get("phone_number", "")
    satisfaction = params.get("satisfaction_score", "")
    phone = normalize_phone(raw_phone)
 
    if not ticket_id or not phone:
        missing = []
        if not ticket_id: missing.append("ticket_id")
        if not phone: missing.append("phone_number")
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "MISSING_PARAMETERS",
            "message": f"Missing: {', '.join(missing)}."
        })
 
    ticket = TICKETS_DB.get(ticket_id)
    if not ticket:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "TICKET_NOT_FOUND",
            "message": f"Ticket '{ticket_id}' not found."
        })
 
    if ticket["phone"] != phone:
        return build_response(ag, path, method, 403, {
            "status": "error",
            "code": "UNAUTHORIZED",
            "message": "Phone number does not match ticket owner."
        })
 
    if ticket["status"] == "closed":
        return build_response(ag, path, method, 409, {
            "status": "error",
            "code": "TICKET_ALREADY_CLOSED",
            "message": f"Ticket {ticket_id} is already closed."
        })
 
    # Validate satisfaction score
    score = None
    if satisfaction:
        try:
            score = int(satisfaction)
            if not 1 <= score <= 5:
                raise ValueError
        except ValueError:
            return build_response(ag, path, method, 400, {
                "status": "error",
                "code": "INVALID_SCORE",
                "message": "Satisfaction score must be between 1 and 5."
            })
 
    now = datetime.datetime.utcnow().isoformat() + "Z"
    TICKETS_DB[ticket_id]["status"] = "closed"
    TICKETS_DB[ticket_id]["resolved_at"] = now
    TICKETS_DB[ticket_id]["updated_at"] = now
    if score:
        TICKETS_DB[ticket_id]["satisfaction_score"] = score
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "message": f"Ticket {ticket_id} has been closed. Thank you for your feedback!",
        "ticket_id": ticket_id,
        "closed_at": now,
        "satisfaction_score": score,
        "feedback_note": "Your feedback helps us improve our service.",
    })
 
 
def account_info(params: dict, ag: str, path: str, method: str) -> dict:
    """Returns full account and billing details for a customer."""
    raw_phone = params.get("phone_number", "")
    phone = normalize_phone(raw_phone)
 
    if not phone:
        return build_response(ag, path, method, 400, {
            "status": "error",
            "code": "INVALID_PHONE",
            "message": f"Invalid phone number: '{raw_phone}'."
        })
 
    user = USERS_DB.get(phone)
    if not user:
        return build_response(ag, path, method, 404, {
            "status": "error",
            "code": "USER_NOT_FOUND",
            "message": f"No account found for {phone}. Please verify the number."
        })
 
    plan = PLANS_DB.get(user["plan_id"], {})
    usage = USAGE_DB.get(phone, {})
    open_tickets = [t for t in TICKETS_DB.values()
                    if t["phone"] == phone and t["status"] in ["open", "in_progress"]]
 
    today = datetime.date.today()
    expiry = datetime.date.fromisoformat(user["plan_expiry"])
    days_left = (expiry - today).days
 
    return build_response(ag, path, method, 200, {
        "status": "success",
        "account": {
            "account_id": user["account_id"],
            "name": user["name"],
            "phone": phone,
            "email": user["email"],
            "account_type": user["account_type"],
            "status": user["status"],
            "kyc_verified": user["kyc_verified"],
            "join_date": user["join_date"],
            "loyalty_points": user["loyalty_points"],
        },
        "device_info": {
            "sim_type": user["sim_type"],
            "device": user["device"],
        },
        "current_plan": {
            "plan_id": plan.get("plan_id"),
            "name": plan.get("name"),
            "price_usd": plan.get("price_usd"),
            "network": plan.get("network"),
            "expiry": user["plan_expiry"],
            "days_remaining": max(0, days_left),
        },
        "billing": {
            "cycle": user["billing_cycle"],
            "auto_pay": user["auto_pay"],
            "outstanding_balance_usd": user["outstanding_balance_usd"],
            "overage_charges_usd": usage.get("overage_charges_usd", 0.00),
            "total_due_usd": round(user["outstanding_balance_usd"] + usage.get("overage_charges_usd", 0.0), 2),
        },
        "active_tickets": len(open_tickets),
        "active_ticket_ids": [t["ticket_id"] for t in open_tickets],
        "alerts": (
            ["⚠️ Account suspended — pay outstanding balance to restore service."]
            if user["status"] == "suspended" else
            [f"⚠️ Plan expires in {days_left} day(s). Consider renewing soon."]
            if days_left <= 5 else []
        ),
    })
 
 
# ═══════════════════════════════════════════════════════════════
#  MAIN LAMBDA HANDLER
# ═══════════════════════════════════════════════════════════════
 
ROUTE_MAP = {
    "/get-plan":       get_plan,
    "/list-plans":     list_plans,
    "/change-plan":    change_plan,
    "/check-usage":    check_usage,
    "/troubleshoot":   troubleshoot,
    "/raise-ticket":   raise_ticket,
    "/track-ticket":   track_ticket,
    "/resolve-ticket": resolve_ticket,
    "/account-info":   account_info,
}
 
 
def lambda_handler(event: dict, context) -> dict:
    logger.info("Event received: %s", json.dumps(event))
 
    try:
        action_group = event.get("actionGroup", "TelecomAgent")
        api_path = event.get("apiPath", "")
        http_method = event.get("httpMethod", "GET").upper()
        params = extract_params(event)
 
        logger.info("Routing: %s %s | params=%s", http_method, api_path, params)
 
        handler = ROUTE_MAP.get(api_path)
        if not handler:
            return build_response(action_group, api_path, http_method, 404, {
                "status": "error",
                "code": "ROUTE_NOT_FOUND",
                "message": f"API endpoint '{api_path}' not found.",
                "available_endpoints": list(ROUTE_MAP.keys()),
            })
 
        return handler(params, action_group, api_path, http_method)
 
    except Exception as exc:
        logger.exception("Unhandled exception: %s", exc)
        return build_response(
            event.get("actionGroup", "TelecomAgent"),
            event.get("apiPath", "/unknown"),
            event.get("httpMethod", "GET"),
            500,
            {
                "status": "error",
                "code": "INTERNAL_ERROR",
                "message": "An unexpected system error occurred. Please try again or contact support at 1-800-TELECOM.",
            }
        )
 