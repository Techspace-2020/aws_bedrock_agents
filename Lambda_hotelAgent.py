import json
import random
import datetime
import logging
from typing import Dict, Any
from http import HTTPStatus

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    try:
        action_group = event['actionGroup']
        apiPath = event['apiPath']
        httpMethod = event['httpMethod']
        parameters = event.get('parameters', [])
        message_version = event.get('messageVersion', 1)

        param_dict = {}

        # 1. Standard Bedrock list format
        parameters = event.get("parameters", [])

        if isinstance(parameters, list):
            for param in parameters:
                if isinstance(param, dict):
                    name = param.get("name")
                    value = param.get("value")
                    if name:
                        param_dict[name] = value

        # 2. Direct dict format
        elif isinstance(parameters, dict):
            param_dict = parameters.copy()

        # 3. 🔥 Bedrock requestBody format (VERY IMPORTANT)
        elif "requestBody" in event:
            try:
                body = event["requestBody"]["content"]["application/json"]["properties"]
                if isinstance(body, dict):
                    param_dict = body
            except Exception:
                pass
       
        if "requestBody" in event:
            try:
                body = event["requestBody"]["content"]["application/json"]

                # Merge body into param_dict
                if isinstance(body, dict):
                    param_dict.update(body)

            except Exception as e:
                logger.error(f"Error parsing requestBody: {e}")

       
        logger.info(f"Final merged params: {param_dict}")

        #Routing logic
        if apiPath == "/check-availability":
            return check_availability(param_dict, action_group, apiPath, httpMethod)

        elif apiPath == "/book-room":
            return book_room(param_dict, action_group, apiPath, httpMethod)

        elif apiPath == "/get-booking":
            return get_booking_details(param_dict, action_group, apiPath, httpMethod)

        elif apiPath == "/cancel-booking":
            return cancel_booking(param_dict, action_group, apiPath, httpMethod)

        elif apiPath == "/hotel-info":
            return get_hotel_info(param_dict, action_group, apiPath, httpMethod)

        elif apiPath == "/customer-query":
            return handle_customer_query(param_dict, action_group, apiPath, httpMethod)

        else:
            response_body = {
                'application/json': {
                    'body': json.dumps({
                        "status": "error",
                        "message": f"Unknown API path {apiPath}"
                    })
                }
            }

        action_response = {
            'actionGroup': action_group,
            'apiPath': apiPath,
            'httpMethod': httpMethod,
            'httpStatusCode': 400,
            'responseBody': response_body
        }

        return {
            'response': action_response,
            'messageVersion': message_version
        }

    except KeyError as e:
        logger.error('Missing required field: %s', str(e))
        return {
            'statusCode': HTTPStatus.BAD_REQUEST,
            'body': f'Error: {str(e)}'
        }

    except Exception as e:
        logger.error('Unexpected error: %s', str(e))
        return {
            'statusCode': HTTPStatus.INTERNAL_SERVER_ERROR,
            'body': 'Internal server error'
        }

HOTEL_INFO = {
    "Grand Empire Hotel": {
        "id": "GAH001",
        "address": "Sector 102, Near Ecospace pritech park Bellandur village, Bengaluru",
        "phone": "+1-800-555-0100",
        "email": "reservations@grandempire.com",
        "star_rating": 5,
        "check_in_time": "15:00",
        "check_out_time": "11:00",
        "amenities": [
            "Rooftop Infinity Pool", "Spa & Wellness Center", "Fitness Center",
            "3 Restaurants & 2 Bars", "Business Center", "Valet Parking",
            "Airport Shuttle", "Concierge", "Kids Club", "Pet Friendly (fee applies)"
        ],
        "policies": {
            "cancellation": "Free cancellation up to 48 hours before check-in. 1-night charge applies within 48 hours.",
            "pets": "Pets allowed with $50/night fee. Max 2 pets, under 30 lbs.",
            "smoking": "Non-smoking property. Smoking only in designated outdoor areas.",
            "payment": "Credit card required at booking. Full payment at check-in.",
            "early_checkin": "Subject to availability. Fee: $50. Request at least 24 hours in advance.",
            "late_checkout": "Subject to availability. Fee: $50 until 2 PM, half-day rate after 2 PM."
        }
    }
}
 
ROOM_TYPES = {
    "standard_king": {
        "name": "Standard King Room",
        "capacity": 2,
        "bed_type": "1 King Bed",
        "size_sqft": 320,
        "base_price": 189.0,
        "amenities": ["City View", "32\" Smart TV", "Mini Fridge", "Coffee Maker", "Free WiFi"],
        "total_rooms": 40
    },
    "deluxe_ocean": {
        "name": "Deluxe Ocean View",
        "capacity": 2,
        "bed_type": "1 King Bed",
        "size_sqft": 420,
        "base_price": 289.0,
        "amenities": ["Ocean View Balcony", "55\" Smart TV", "Minibar", "Nespresso Machine", "Free WiFi", "Bathrobe & Slippers"],
        "total_rooms": 25
    },
    "family_suite": {
        "name": "Family Suite",
        "capacity": 4,
        "bed_type": "1 King + 2 Twin Beds",
        "size_sqft": 650,
        "base_price": 449.0,
        "amenities": ["Living Area", "Ocean View", "2 Bathrooms", "Kitchenette", "55\" Smart TV", "Free WiFi", "Kids Welcome Pack"],
        "total_rooms": 15
    },
    "presidential_suite": {
        "name": "Presidential Suite",
        "capacity": 4,
        "bed_type": "1 King + Sofa Bed",
        "size_sqft": 1200,
        "base_price": 899.0,
        "amenities": ["360° Panoramic View", "Private Terrace", "Butler Service", "Jacuzzi", "Dining Room for 8", "Premium Minibar", "Private Check-in"],
        "total_rooms": 3
    },
    "standard_double": {
        "name": "Standard Double Room",
        "capacity": 2,
        "bed_type": "2 Double Beds",
        "size_sqft": 300,
        "base_price": 169.0,
        "amenities": ["Garden View", "32\" Smart TV", "Coffee Maker", "Free WiFi"],
        "total_rooms": 30
    }
}
 
# In-memory bookings store (simulates DB)
BOOKINGS_DB = {
    "BK100001": {
        "booking_id": "BK100001",
        "guest_name": "Alice Johnson",
        "email": "alice@example.com",
        "phone": "+1-555-0101",
        "room_type": "deluxe_ocean",
        "check_in": "2026-04-20",
        "check_out": "2026-04-23",
        "guests": 2,
        "total_price": 867.0,
        "status": "confirmed",
        "special_requests": "High floor, late check-out if possible"
    },
    "BK100002": {
        "booking_id": "BK100002",
        "guest_name": "Bob Martinez",
        "email": "bob@example.com",
        "phone": "+1-555-0202",
        "room_type": "family_suite",
        "check_in": "2026-05-01",
        "check_out": "2026-05-05",
        "guests": 4,
        "total_price": 1796.0,
        "status": "confirmed",
        "special_requests": "Crib needed for infant"
    }
}
 
# Simulated occupancy (rooms booked for date ranges)
OCCUPANCY = {
    "deluxe_ocean": [
        {"check_in": "2026-04-18", "check_out": "2026-04-22", "count": 20},
        {"check_in": "2026-04-25", "check_out": "2026-04-30", "count": 24},
    ],
    "presidential_suite": [
        {"check_in": "2026-04-15", "check_out": "2026-04-20", "count": 3},
    ]
}
 
FAQ_DB = {
    "wifi": "Complimentary high-speed WiFi is available throughout the hotel. Network: GrandAzure-Guest, Password provided at check-in.",
    "parking": "Valet parking available at $35/night. Self-parking at $20/night in nearby garage (2-min walk).",
    "airport": "Airport shuttle runs every 2 hours from 6 AM to 10 PM. Cost: $25/person. Private transfer: $85.",
    "restaurant": "Three dining options: Azure (fine dining, 6PM-10PM), Breeze Bistro (casual, 7AM-11PM), Pool Bar (11AM-8PM).",
    "spa": "Spa open daily 9AM-9PM. Reservations recommended. Services from $80. Hotel guests receive 10% discount.",
    "pool": "Rooftop infinity pool open 7AM-10PM. Heated year-round. Towels provided. Adults-only 8-10 PM.",
    "gym": "Fitness center open 24/7. Complimentary for all guests. Personal training available ($75/session).",
    "breakfast": "Breakfast not included in standard rate. Buffet breakfast: $28/person. Add to booking for $22/person.",
    "checkout": "Standard check-out is 11:00 AM. Late check-out until 2 PM for $50 (subject to availability).",
    "checkin": "Standard check-in is 3:00 PM. Early check-in from 12 PM for $50 (subject to availability). Luggage storage always free."
}
 
 
# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────
def generate_booking_id():
    num = random.randint(100003, 999999)
    return f"BK{num}"
 
def parse_date(date_str):
    try:
        return datetime.datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        return None
 
def calculate_nights(check_in_str, check_out_str):
    ci = parse_date(check_in_str)
    co = parse_date(check_out_str)
    if not ci or not co:
        return None
    delta = (co - ci).days
    return delta if delta > 0 else None
 
def get_available_rooms_count(room_type_key, check_in_str, check_out_str):
    """Returns number of available rooms (simulated logic)."""
    if room_type_key not in ROOM_TYPES:
        return 0
    total = ROOM_TYPES[room_type_key]["total_rooms"]
    booked = 0
    ci = parse_date(check_in_str)
    co = parse_date(check_out_str)
    if not ci or not co:
        return -1
    for occ in OCCUPANCY.get(room_type_key, []):
        occ_ci = parse_date(occ["check_in"])
        occ_co = parse_date(occ["check_out"])
        # Overlap check
        if occ_ci < co and occ_co > ci:
            booked += occ["count"]
    return max(0, total - booked)
 
def validate_dates(check_in_str, check_out_str):
    today = datetime.date.today()
    ci = parse_date(check_in_str)
    co = parse_date(check_out_str)
    if not ci:
        return False, "Invalid check-in date format. Please use YYYY-MM-DD."
    if not co:
        return False, "Invalid check-out date format. Please use YYYY-MM-DD."
    if ci < today:
        return False, f"Check-in date {check_in_str} is in the past. Please select a future date."
    if co <= ci:
        return False, "Check-out date must be after check-in date."
    nights = (co - ci).days
    if nights > 30:
        return False, "Maximum stay is 30 nights. Please contact reservations for extended stays."
    return True, "valid"
 
def build_response(action_group, api_path, http_method, http_status, body_dict):
    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup": action_group,
            "apiPath": api_path,
            "httpMethod": http_method,
            "httpStatusCode": http_status,
            "responseBody": {
                "application/json": {
                    "body": json.dumps(body_dict)
                }
            }
        }
    }
 
 
# ─────────────────────────────────────────────
# ACTION GROUP HANDLERS
# ─────────────────────────────────────────────
 
def check_availability(params, action_group, api_path, http_method):
    """Checks room availability for given dates and room type."""
    try:
        check_in = params.get("check_in_date", "").strip()
        check_out = params.get("check_out_date", "").strip()
        room_type = params.get("room_type", "").strip().lower().replace(" ", "_")
        guests = int(params.get("guests", 2))
 
        if not check_in or not check_out:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Both check_in_date and check_out_date are required (format: YYYY-MM-DD)."
            })
 
        valid, msg = validate_dates(check_in, check_out)
        if not valid:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error", "message": msg
            })
 
        nights = calculate_nights(check_in, check_out)
        results = []
 
        # If specific room type requested
        if room_type and room_type in ROOM_TYPES:
            room = ROOM_TYPES[room_type]
            if guests > room["capacity"]:
                return build_response(action_group, api_path, http_method, 200, {
                    "status": "unavailable",
                    "message": f"The {room['name']} accommodates up to {room['capacity']} guests. "
                               f"You searched for {guests} guests. Please choose a larger room type."
                })
            avail = get_available_rooms_count(room_type, check_in, check_out)
            results.append({
                "room_type": room_type,
                "room_name": room["name"],
                "available_rooms": avail,
                "capacity": room["capacity"],
                "bed_type": room["bed_type"],
                "size_sqft": room["size_sqft"],
                "price_per_night": room["base_price"],
                "total_price": round(room["base_price"] * nights, 2),
                "nights": nights,
                "amenities": room["amenities"],
                "available": avail > 0
            })
        else:
            # Return all room types that fit guest count
            for rt_key, room in ROOM_TYPES.items():
                if guests <= room["capacity"]:
                    avail = get_available_rooms_count(rt_key, check_in, check_out)
                    results.append({
                        "room_type": rt_key,
                        "room_name": room["name"],
                        "available_rooms": avail,
                        "capacity": room["capacity"],
                        "bed_type": room["bed_type"],
                        "price_per_night": room["base_price"],
                        "total_price": round(room["base_price"] * nights, 2),
                        "nights": nights,
                        "available": avail > 0
                    })
 
        available_options = [r for r in results if r["available"]]
        return build_response(action_group, api_path, http_method, 200, {
            "status": "success",
            "check_in": check_in,
            "check_out": check_out,
            "nights": nights,
            "guests": guests,
            "total_options": len(results),
            "available_count": len(available_options),
            "rooms": results,
            "message": f"Found {len(available_options)} available room type(s) for your stay." if available_options
                       else "No rooms available for the selected dates. Try different dates or contact us directly."
        })
 
    except ValueError as e:
        logger.error(f"ValueError in check_availability: {e}")
        return build_response(action_group, api_path, http_method, 400, {
            "status": "error",
            "message": "Invalid input. Please ensure guests is a number and dates are in YYYY-MM-DD format."
        })
    except Exception as e:
        logger.error(f"Unexpected error in check_availability: {e}")
        return build_response(action_group, api_path, http_method, 500, {
            "status": "error",
            "message": "An unexpected error occurred while checking availability. Please try again."
        })
 
 
def book_room(params, action_group, api_path, http_method):
    """Creates a new hotel booking."""
    try:
        guest_name = params.get("guest_name", "").strip()
        email = params.get("email", "").strip().lower()
        phone = params.get("phone", "").strip()
        room_type = params.get("room_type", "").strip().lower().replace(" ", "_")
        check_in = params.get("check_in_date", "").strip()
        check_out = params.get("check_out_date", "").strip()
        guests = int(params.get("guests", 2))
        special_requests = params.get("special_requests", "None").strip()
 
        # Validate required fields
        missing = []
        if not guest_name: missing.append("guest_name")
        if not email: missing.append("email")
        if not room_type: missing.append("room_type")
        if not check_in: missing.append("check_in_date")
        if not check_out: missing.append("check_out_date")
 
        if missing:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": f"Missing required fields: {', '.join(missing)}. Please provide all required information."
            })
 
        # Basic email validation
        if "@" not in email or "." not in email:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Invalid email address format. Please provide a valid email."
            })
 
        # Validate room type
        if room_type not in ROOM_TYPES:
            valid_types = ", ".join(ROOM_TYPES.keys())
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": f"Invalid room type '{room_type}'. Valid options are: {valid_types}"
            })
 
        # Validate dates
        valid, msg = validate_dates(check_in, check_out)
        if not valid:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error", "message": msg
            })
 
        # Validate guest capacity
        room = ROOM_TYPES[room_type]
        if guests > room["capacity"]:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": f"The {room['name']} accommodates up to {room['capacity']} guests. "
                           f"You requested {guests}. Please choose a suitable room type."
            })
 
        if guests < 1:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Number of guests must be at least 1."
            })
 
        # Check availability
        avail = get_available_rooms_count(room_type, check_in, check_out)
        if avail <= 0:
            return build_response(action_group, api_path, http_method, 200, {
                "status": "unavailable",
                "message": f"Sorry, the {room['name']} is fully booked for {check_in} to {check_out}. "
                           "Please try different dates or choose another room type."
            })
 
        # Create booking
        nights = calculate_nights(check_in, check_out)
        total_price = round(room["base_price"] * nights, 2)
        booking_id = generate_booking_id()
 
        booking = {
            "booking_id": booking_id,
            "guest_name": guest_name,
            "email": email,
            "phone": phone if phone else "Not provided",
            "room_type": room_type,
            "room_name": room["name"],
            "check_in": check_in,
            "check_out": check_out,
            "guests": guests,
            "nights": nights,
            "price_per_night": room["base_price"],
            "total_price": total_price,
            "status": "confirmed",
            "special_requests": special_requests,
            "hotel_policies": {
                "check_in_time": "3:00 PM",
                "check_out_time": "11:00 AM",
                "cancellation": "Free cancellation up to 48 hours before check-in."
            }
        }
        BOOKINGS_DB[booking_id] = booking
 
        return build_response(action_group, api_path, http_method, 200, {
            "status": "success",
            "message": f"Booking confirmed! Your booking ID is {booking_id}. A confirmation will be sent to {email}.",
            "booking": booking
        })
 
    except ValueError:
        return build_response(action_group, api_path, http_method, 400, {
            "status": "error",
            "message": "Invalid value for guests. Please provide a valid number."
        })
    except Exception as e:
        logger.error(f"Unexpected error in book_room: {e}")
        return build_response(action_group, api_path, http_method, 500, {
            "status": "error",
            "message": "An unexpected error occurred while creating your booking. Please try again or contact support."
        })
 
 
def get_booking_details(params, action_group, api_path, http_method):
    """Retrieves booking details by booking ID."""
    try:
        booking_id = params.get("booking_id", "").strip().upper()
        email = params.get("email", "").strip().lower()
 
        if not booking_id:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Booking ID is required. Please provide your booking ID (e.g., BK100001)."
            })
 
        if booking_id not in BOOKINGS_DB:
            return build_response(action_group, api_path, http_method, 404, {
                "status": "not_found",
                "message": f"No booking found with ID '{booking_id}'. Please check your booking ID and try again. "
                           "Your booking ID is in the confirmation email (format: BKxxxxxx)."
            })
 
        booking = BOOKINGS_DB[booking_id]
 
        # Optional email verification for security
        if email and booking.get("email") != email:
            return build_response(action_group, api_path, http_method, 403, {
                "status": "error",
                "message": "The email address provided does not match the booking. Please verify your details."
            })
 
        # Calculate days until check-in
        today = datetime.date.today()
        ci = parse_date(booking["check_in"])
        days_until_checkin = (ci - today).days if ci else "N/A"
 
        return build_response(action_group, api_path, http_method, 200, {
            "status": "success",
            "booking": booking,
            "days_until_checkin": days_until_checkin,
            "can_cancel_free": days_until_checkin > 2 if isinstance(days_until_checkin, int) else False
        })
 
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}")
        return build_response(action_group, api_path, http_method, 500, {
            "status": "error",
            "message": "An unexpected error occurred while retrieving your booking. Please try again."
        })
 
 
def cancel_booking(params, action_group, api_path, http_method):
    """Cancels an existing booking with policy enforcement."""
    try:
        # ✅ SAFE EXTRACTION (fix None crash issue)
        booking_id = str(params.get("booking_id", "")).strip().upper()
        email = str(params.get("email", "")).strip().lower()
        reason = str(params.get("reason", "Not provided")).strip()

        # ✅ Normalize booking_id (handles messy inputs)
        if booking_id:
            if not booking_id.startswith("BK"):
                # Try extracting BK pattern from string
                import re
                match = re.search(r"BK\d+", booking_id.upper())
                if match:
                    booking_id = match.group()

        # ✅ Validate booking_id
        if not booking_id:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Booking ID is required to process cancellation."
            })

        # ✅ Validate email (better check)
        if not email or "@" not in email:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Valid email address is required to verify and process cancellation."
            })

        # ✅ Booking existence check
        if booking_id not in BOOKINGS_DB:
            return build_response(action_group, api_path, http_method, 404, {
                "status": "not_found",
                "message": f"No booking found with ID '{booking_id}'. Please verify your booking ID."
            })

        booking = BOOKINGS_DB[booking_id]

        # ✅ Email verification
        if booking.get("email") != email:
            return build_response(action_group, api_path, http_method, 403, {
                "status": "error",
                "message": "Email does not match our records for this booking. Cancellation denied for security."
            })

        # ✅ Already cancelled check
        if booking.get("status") == "cancelled":
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": f"Booking {booking_id} has already been cancelled."
            })

        # ✅ Date validation
        today = datetime.date.today()
        ci = parse_date(booking.get("check_in"))

        if not ci:
            return build_response(action_group, api_path, http_method, 500, {
                "status": "error",
                "message": "Invalid booking data. Please contact support."
            })

        days_until_checkin = (ci - today).days

        if days_until_checkin < 0:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "This booking cannot be cancelled as the check-in date has passed. Please contact the front desk directly."
            })

        # ✅ Cancellation policy (unchanged logic)
        if days_until_checkin >= 2:
            refund_amount = booking["total_price"]
            refund_status = "full_refund"
            penalty_msg = "You will receive a full refund."
        else:
            per_night = booking.get(
                "price_per_night",
                ROOM_TYPES.get(booking["room_type"], {}).get("base_price", 0)
            )
            refund_amount = max(0, round(booking["total_price"] - per_night, 2))
            refund_status = "partial_refund"
            penalty_msg = (
                f"Late cancellation policy applies: 1-night charge (${per_night:.2f}). "
                f"Refund: ${refund_amount:.2f}."
            )

        # ✅ Process cancellation
        BOOKINGS_DB[booking_id]["status"] = "cancelled"
        BOOKINGS_DB[booking_id]["cancellation_reason"] = reason
        BOOKINGS_DB[booking_id]["cancelled_on"] = str(today)
        BOOKINGS_DB[booking_id]["refund_amount"] = refund_amount

        return build_response(action_group, api_path, http_method, 200, {
            "status": "success",
            "message": f"Booking {booking_id} has been successfully cancelled. {penalty_msg} "
                       "Refund (if applicable) will be processed within 5-7 business days.",
            "cancellation": {
                "booking_id": booking_id,
                "guest_name": booking["guest_name"],
                "original_check_in": booking["check_in"],
                "original_check_out": booking["check_out"],
                "room_name": booking.get("room_name", booking["room_type"]),
                "total_paid": booking["total_price"],
                "refund_amount": refund_amount,
                "refund_status": refund_status,
                "reason": reason
            }
        })

    except Exception as e:
        logger.error(f"Unexpected error in cancel_booking: {e}")
        return build_response(action_group, api_path, http_method, 500, {
            "status": "error",
            "message": "An unexpected error occurred during cancellation. Please contact support."
        })
 
def get_hotel_info(params, action_group, api_path, http_method):
    """Returns hotel information, amenities, and policies."""
    try:
        # ✅ Safe param handling
        if not isinstance(params, dict):
            params = {}

        info_type = str(params.get("info_type", "general")).strip().lower()

        hotel_name = "Grand Azure Hotel"

        # ✅ Safe hotel fetch
        hotel = HOTEL_INFO.get(hotel_name)
        if not hotel:
            return build_response(action_group, api_path, http_method, 500, {
                "status": "error",
                "message": "Hotel information is currently unavailable."
            })

        # ✅ Amenities
        if info_type == "amenities":
            amenities = hotel.get("amenities", [])
            return build_response(action_group, api_path, http_method, 200, {
                "status": "success",
                "hotel": hotel_name,
                "amenities": amenities,
                "message": f"{hotel_name} offers {len(amenities)} world-class amenities."
            })

        # ✅ Policies
        elif info_type == "policies":
            return build_response(action_group, api_path, http_method, 200, {
                "status": "success",
                "hotel": hotel_name,
                "policies": hotel.get("policies", {})
            })

        # ✅ Rooms
        elif info_type == "rooms":
            rooms_summary = []

            for rt_key, room in ROOM_TYPES.items():
                rooms_summary.append({
                    "type": rt_key,
                    "name": room.get("name"),
                    "capacity": room.get("capacity"),
                    "bed_type": room.get("bed_type"),
                    "size_sqft": room.get("size_sqft"),
                    "price_per_night": room.get("base_price"),
                    "key_amenities": room.get("amenities", [])[:4]
                })

            return build_response(action_group, api_path, http_method, 200, {
                "status": "success",
                "hotel": hotel_name,
                "room_types": rooms_summary,
                "message": f"{hotel_name} offers {len(rooms_summary)} room categories."
            })

        # ✅ Contact
        elif info_type == "contact":
            return build_response(action_group, api_path, http_method, 200, {
                "status": "success",
                "hotel": hotel_name,
                "contact": {
                    "address": hotel.get("address"),
                    "phone": hotel.get("phone"),
                    "email": hotel.get("email"),
                    "check_in_time": hotel.get("check_in_time"),
                    "check_out_time": hotel.get("check_out_time")
                }
            })

        # ✅ General
        else:
            return build_response(action_group, api_path, http_method, 200, {
                "status": "success",
                "hotel": hotel_name,
                "hotel_id": hotel.get("id"),
                "star_rating": hotel.get("star_rating"),
                "address": hotel.get("address"),
                "phone": hotel.get("phone"),
                "email": hotel.get("email"),
                "check_in_time": hotel.get("check_in_time"),
                "check_out_time": hotel.get("check_out_time"),
                "total_amenities": len(hotel.get("amenities", [])),
                "room_categories": len(ROOM_TYPES),
                "highlights": [
                    "5-Star Beachfront Property",
                    "Rooftop Infinity Pool",
                    "Award-winning Spa",
                    "3 Restaurants & 2 Bars",
                    "Direct Beach Access"
                ]
            })

    except Exception as e:
        logger.error(f"Unexpected error in get_hotel_info: {str(e)}", exc_info=True)

        return build_response(action_group, api_path, http_method, 500, {
            "status": "error",
            "message": "An unexpected error occurred while retrieving hotel information. Please try again."
        })
 
 
def check_availability(params, action_group, api_path, http_method):
    """Handles common customer FAQs using the FAQ database."""
    try:
        query_topic = params.get("topic", "").strip().lower()
        query_text = params.get("query", "").strip().lower()
 
        if not query_topic and not query_text:
            return build_response(action_group, api_path, http_method, 400, {
                "status": "error",
                "message": "Please provide a topic or query. Available topics: wifi, parking, airport, restaurant, "
                           "spa, pool, gym, breakfast, checkout, checkin."
            })
 
        # Search by topic first
        matched_answer = None
        matched_topic = None
 
        if query_topic in FAQ_DB:
            matched_answer = FAQ_DB[query_topic]
            matched_topic = query_topic
        else:
            # Keyword search in query text
            for key, answer in FAQ_DB.items():
                if key in query_text or key in query_topic:
                    matched_answer = answer
                    matched_topic = key
                    break
 
        if matched_answer:
            return build_response(action_group, api_path, http_method, 200, {
                "status": "success",
                "topic": matched_topic,
                "answer": matched_answer,
                "related_topics": [k for k in FAQ_DB.keys() if k != matched_topic][:5]
            })
        else:
            return build_response(action_group, api_path, http_method, 200, {
                "status": "not_found",
                "message": "I couldn't find a specific answer to your query. "
                           "Please contact our concierge at +1-800-555-0100 or reservations@grandazure.com.",
                "available_topics": list(FAQ_DB.keys()),
                "faq_hint": "Try asking about: wifi, parking, airport shuttle, restaurant, spa, pool, gym, breakfast, check-in, or check-out."
            })
 
    except Exception as e:
        logger.error(f"Unexpected error in handle_customer_query: {e}")
        return build_response(action_group, api_path, http_method, 500, {
            "status": "error",
            "message": "An unexpected error occurred. Please contact our support team directly."
        })