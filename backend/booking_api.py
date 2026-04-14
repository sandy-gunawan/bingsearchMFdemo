"""
Dummy Hotel Booking API — in-memory reservation system.
Mounted on the Agent Framework server at /api/*.
"""
import uuid
from datetime import datetime

# In-memory booking store
_bookings: dict[str, dict] = {}

# Hotel room inventory (from AI Search data)
_inventory = {
    "HTL-001": {"name": "Senayan Grand Hotel", "rooms": {"deluxe": 20, "executive": 10, "suite": 5, "presidential_suite": 2}},
    "HTL-002": {"name": "SCBD Business Hotel", "rooms": {"standard": 30, "business": 15, "suite": 8, "deluxe": 12}},
    "HTL-003": {"name": "Thamrin City Inn", "rooms": {"standard": 40, "twin": 20, "family": 10}},
    "HTL-004": {"name": "Azure Bay Resort", "rooms": {"standard": 25, "deluxe": 15, "suite": 8, "family_room": 10}},
    "HTL-005": {"name": "Jakarta Business Suites", "rooms": {"business_suite": 20, "executive_suite": 10, "presidential_suite": 3}},
    "HTL-006": {"name": "Bali Cloud Villa", "rooms": {"garden_villa": 10, "pool_villa": 8, "beachfront_villa": 5, "presidential_villa": 2}},
    "HTL-007": {"name": "Ubud Jungle Retreat", "rooms": {"garden_room": 15, "deluxe": 10, "jungle_suite": 8, "treehouse": 4}},
    "HTL-008": {"name": "Singapore Marina Hotel", "rooms": {"deluxe": 30, "premier": 20, "suite": 10, "presidential_suite": 3}},
    "HTL-009": {"name": "Orchard Budget Inn", "rooms": {"standard": 40, "twin": 20, "triple": 10}},
    "HTL-010": {"name": "KL Skyline Hotel", "rooms": {"standard": 25, "deluxe": 15, "executive": 10, "sky_suite": 5}},
    "HTL-011": {"name": "Bangkok Grand Palace Hotel", "rooms": {"deluxe": 20, "river_view_suite": 10, "presidential_suite": 3}},
    "HTL-012": {"name": "Sukhumvit Boutique Hotel", "rooms": {"standard": 30, "deluxe": 15, "junior_suite": 8}},
}

# Prices (matching AI Search data)
_prices = {
    "HTL-001": {"deluxe": 185, "executive": 260, "suite": 420},
    "HTL-002": {"standard": 95, "business": 145, "suite": 220},
    "HTL-003": {"standard": 45, "twin": 55},
    "HTL-004": {"standard": 120, "deluxe": 175, "suite": 310},
    "HTL-005": {"business_suite": 140, "executive_suite": 195},
    "HTL-006": {"garden_villa": 280, "pool_villa": 450, "beachfront_villa": 680},
    "HTL-007": {"garden_room": 110, "jungle_suite": 195, "treehouse": 250},
    "HTL-008": {"deluxe": 320, "premier": 420},
    "HTL-009": {"standard": 89},
    "HTL-010": {"standard": 105, "executive": 170},
    "HTL-011": {"deluxe": 245, "river_view_suite": 395},
    "HTL-012": {"standard": 65, "junior_suite": 95},
}


def check_availability(hotel_id: str, room_type: str, check_in: str, check_out: str) -> dict:
    """Check room availability for given dates."""
    if hotel_id not in _inventory:
        return {"available": False, "error": f"Hotel {hotel_id} not found"}

    hotel = _inventory[hotel_id]
    rooms = hotel["rooms"]

    if room_type not in rooms:
        return {"available": False, "error": f"Room type '{room_type}' not available. Options: {list(rooms.keys())}"}

    # Count existing bookings for this room type and dates
    booked = sum(
        1 for b in _bookings.values()
        if b["hotel_id"] == hotel_id
        and b["room_type"] == room_type
        and b["status"] == "confirmed"
        and not (b["check_out"] <= check_in or b["check_in"] >= check_out)
    )

    available_count = rooms[room_type] - booked
    price = _prices.get(hotel_id, {}).get(room_type, 0)

    # Calculate nights
    try:
        ci = datetime.strptime(check_in, "%Y-%m-%d")
        co = datetime.strptime(check_out, "%Y-%m-%d")
        nights = (co - ci).days
    except ValueError:
        nights = 1

    return {
        "available": available_count > 0,
        "hotel_id": hotel_id,
        "hotel_name": hotel["name"],
        "room_type": room_type,
        "rooms_available": available_count,
        "price_per_night": price,
        "total_price": price * nights,
        "nights": nights,
        "check_in": check_in,
        "check_out": check_out,
        "currency": "USD",
    }


def book_hotel(hotel_id: str, room_type: str, check_in: str, check_out: str, guest_name: str) -> dict:
    """Create a hotel reservation."""
    # Check availability first
    avail = check_availability(hotel_id, room_type, check_in, check_out)
    if not avail.get("available"):
        return {"success": False, "error": avail.get("error", "No rooms available for these dates")}

    booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
    booking = {
        "booking_id": booking_id,
        "hotel_id": hotel_id,
        "hotel_name": avail["hotel_name"],
        "room_type": room_type,
        "check_in": check_in,
        "check_out": check_out,
        "nights": avail["nights"],
        "price_per_night": avail["price_per_night"],
        "total_price": avail["total_price"],
        "currency": "USD",
        "guest_name": guest_name,
        "status": "confirmed",
        "created_at": datetime.utcnow().isoformat(),
        "confirmation_message": f"Booking confirmed! Your reservation at {avail['hotel_name']} ({room_type}) from {check_in} to {check_out} ({avail['nights']} nights) is secured. Total: ${avail['total_price']} USD. Confirmation: {booking_id}",
    }

    _bookings[booking_id] = booking
    return {"success": True, **booking}


def get_booking(booking_id: str) -> dict:
    """Get booking details by ID."""
    if booking_id not in _bookings:
        return {"error": f"Booking {booking_id} not found"}
    return _bookings[booking_id]
