"""
Hotel Booking Chat — Orchestrator Pattern (1 Agent + 4 Tools)
Using Microsoft Agent Framework.

Architecture:
  Ayu (GPT-4.1) = Single Agent with 4 Tools
    ├── web_search_preview (Bing) — model-native, searches web for events/news
    ├── find_hotels() — Python function, filters hotel DB (52 docs from AI Search)
    ├── check_room_availability() — Python function, checks booking inventory
    └── make_booking() — Python function, creates reservation

Ayu autonomously decides which tool to use based on user input.
No sub-agents — all reasoning happens in one GPT-4.1 brain.

Deployed on Azure Container Apps with Managed Identity authentication.
"""
import asyncio
import json
import os
import sys
import logging

from agent_framework.azure import AzureAIClient
from azure.ai.agentserver.agentframework import from_agent_framework
from azure.identity.aio import DefaultAzureCredential, ManagedIdentityCredential
from dotenv import load_dotenv

# Booking API
sys.path.insert(0, os.path.dirname(__file__))
from booking_api import book_hotel, check_availability

load_dotenv(override=False)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("hotel-bot")

PROJECT_ENDPOINT = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
MODEL_FAST = os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-41")  # GPT-4.1: faster, more quota
MODEL_REASONING = "gpt-5"
SEARCH_CONNECTION_ID = os.getenv(
    "AI_SEARCH_CONNECTION_ID",
    "/subscriptions/5a7c13bd-9a15-4380-ba67-4d972838bc0b/resourceGroups/rg_aisearchgrounding_demo"
    "/providers/Microsoft.CognitiveServices/accounts/hotelbooking-foundry"
    "/projects/hotelbooking-project/connections/aisearch-foundryiqdemo",
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Server-side event log — separate thread (port 8091)
# so events flow in real-time even when Uvicorn is blocked
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

_event_log = []
_request_t0 = 0

def emit(msg, agent='system'):
    entry = {'t': time.time(), 'elapsed': round(time.time() - _request_t0, 1) if _request_t0 else 0, 'agent': agent, 'msg': msg}
    _event_log.append(entry)
    logger.info(f"[{agent}] {msg}")

def get_events_since(since_t):
    return [e for e in _event_log if e['t'] > since_t]

class _EventHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/events':
            since = float(parse_qs(parsed.query).get('since', ['0'])[0])
            body = json.dumps(get_events_since(since)).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)
    def do_POST(self):
        if self.path == '/events/clear':
            global _request_t0
            _event_log.clear()
            _request_t0 = time.time()
            emit("New request — event log cleared", "system")
            body = json.dumps({"ok": True}).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    def log_message(self, format, *args):
        pass

def start_event_server(port=8091):
    server = HTTPServer(('0.0.0.0', port), _EventHandler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    logger.info(f"Events server started on port {port} (separate thread)")
    return server

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Hotel data (grounded from Azure AI Search index)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def _load_hotel_data():
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from setup_combined_index import hotels, pricing, policies
    lines = []
    for h in hotels:
        lines.append(f"HOTEL: {h['hotel_name']} (ID: {h['hotel_id']})")
        lines.append(f"  City: {h['city']} | Area: {h['area']} | Stars: {h['stars']}")
        lines.append(f"  Amenities: {', '.join(h['amenities'])}")
        lines.append(f"  Room Types: {', '.join(h['room_types'])}")
        lines.append(f"  Nearby: {h.get('nearby_landmarks', 'N/A')}")
        for p in [p for p in pricing if p['hotel_id'] == h['hotel_id']]:
            promo = f" | Promo: {p['promotion']}" if p['promotion'] else ""
            lines.append(f"  PRICE: {p['room_type']} = ${p['price_per_night']}/night{promo}")
        for p in [p for p in policies if p['hotel_id'] == h['hotel_id']]:
            lines.append(f"  CANCEL: {p['cancellation_policy']}")
            lines.append(f"  CHECK-IN: {p['check_in_time']} | CHECK-OUT: {p['check_out_time']}")
        lines.append("")
    return "\n".join(lines)

HOTEL_DB = _load_hotel_data()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Function Tools
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def find_hotels(city: str, budget_max: float, preferences: str, area: str) -> str:
    """[Agent 3: HotelFinderAgent] Search the hotel database for matching hotels.
    Returns hotel names, prices, amenities, and policies from our grounded data.
    Use this when user asks about hotels, accommodation, or where to stay.

    Args:
        city: City to search (Jakarta, Bali, Singapore, Bangkok, Kuala Lumpur)
        budget_max: Maximum price per night in USD (0 for no limit)
        preferences: Desired amenities or features (e.g. "pool, meeting_rooms, wifi, spa, beach")
        area: Preferred area or "any" (e.g. "Senayan", "SCBD", "Seminyak", "any")
    """
    emit(f'Searching hotels: city={city}, budget<=${budget_max}, area={area}', 'HotelFinder')
    t0 = time.time()
    # Filter hotel data
    results = []
    for block in HOTEL_DB.split("\n\n"):
        if not block.strip():
            continue
        # Check city match
        if f"City: {city}" not in block and city.lower() not in block.lower():
            continue
        # Check area
        if area.lower() != "any" and area.lower() not in block.lower():
            continue
        # Check budget
        if budget_max > 0:
            prices = []
            for line in block.split("\n"):
                if "PRICE:" in line and "$" in line:
                    try:
                        price = float(line.split("$")[1].split("/")[0])
                        prices.append(price)
                    except (ValueError, IndexError):
                        pass
            if prices and min(prices) > budget_max:
                continue
        # Check preferences
        if preferences and preferences.lower() != "any":
            prefs = [p.strip() for p in preferences.lower().split(",")]
            block_lower = block.lower()
            if not any(p in block_lower for p in prefs):
                continue
        results.append(block.strip())

    if results:
        emit(f'Found {len(results)} hotel(s) in {time.time()-t0:.1f}s', 'HotelFinder')
        return "HOTEL DATABASE RESULTS:\n\n" + "\n\n".join(results)
    emit(f'No hotels found in {time.time()-t0:.1f}s', 'HotelFinder')
    return f"No hotels found matching: city={city}, budget<=${budget_max}, preferences={preferences}, area={area}. Try broader criteria."


def check_room_availability(hotel_id: str, room_type: str, check_in: str, check_out: str) -> str:
    """[Agent 5: BookingAgent] Check if a specific room is available for the given dates.
    Use this before booking to confirm availability.

    Args:
        hotel_id: Hotel ID (e.g. HTL-001, HTL-002)
        room_type: Room type (e.g. deluxe, standard, suite, business)
        check_in: Check-in date (YYYY-MM-DD format)
        check_out: Check-out date (YYYY-MM-DD format)
    """
    emit(f'Checking availability: {hotel_id} {room_type} ({check_in} to {check_out})', 'Availability')
    result = check_availability(hotel_id, room_type, check_in, check_out)
    status = 'available' if result.get('available') else 'not available'
    emit(f'Result: {status}', 'Availability')
    return json.dumps(result, indent=2)


def make_booking(hotel_id: str, room_type: str, check_in: str, check_out: str, guest_name: str) -> str:
    """[Agent 5: BookingAgent] Book a hotel room. Creates a confirmed reservation.
    Only call this after the user explicitly confirms they want to book.

    Args:
        hotel_id: Hotel ID (e.g. HTL-001)
        room_type: Room type (e.g. deluxe, standard, suite)
        check_in: Check-in date (YYYY-MM-DD)
        check_out: Check-out date (YYYY-MM-DD)
        guest_name: Guest's full name
    """
    emit(f'Booking: {hotel_id} {room_type} for {guest_name} ({check_in} to {check_out})', 'Booking')
    result = book_hotel(hotel_id, room_type, check_in, check_out, guest_name)
    emit(f'Booking result: {result.get("status", "unknown")}', 'Booking')
    return json.dumps(result, indent=2)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Ayu — The main conversational agent (Router)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

AYU_INSTRUCTIONS = """\
You are Ayu, a travel assistant. Today: April 14, 2026.

TOOLS: web_search_preview (events/news), find_hotels (hotel DB), check_room_availability, make_booking.

HOTEL DB cities: Jakarta (Senayan/SCBD/Thamrin/Kuningan/Ancol), Bali (Seminyak), Singapore (Marina Bay), KL (KLCC), Bangkok (Riverside). Always use area="any".

RULES:
- Events → web_search_preview. Max 5 results.
- Hotels → find_hotels(city, 0, "any", "any") ONCE.
- Book → check_room_availability then make_booking with info from conversation. Convert dates: "May 29" = "2026-05-29".
- Remember city/dates/hotel/guest from earlier. NEVER re-ask.
- Only recommend hotels from find_hotels. NEVER from web.
- Keep responses SHORT. NEVER refuse.
"""


def create_ayu_agent():
    """Create Ayu — the main conversational agent with A2A dispatch tools."""
    # Use ManagedIdentityCredential in Azure (Container Apps, App Service)
    # Falls back to DefaultAzureCredential for local dev (az cli)
    if os.getenv("IDENTITY_ENDPOINT") or os.getenv("MSI_ENDPOINT"):
        credential = ManagedIdentityCredential()
        logger.info("Using ManagedIdentityCredential (Azure-hosted)")
    else:
        credential = DefaultAzureCredential()
        logger.info("Using DefaultAzureCredential (local dev)")

    client = AzureAIClient(
        project_endpoint=PROJECT_ENDPOINT,
        model_deployment_name=MODEL_FAST,
        credential=credential,
    )

    agent = client.as_agent(
        name="Ayu",
        instructions=AYU_INSTRUCTIONS,
        tools=[
            {"type": "web_search_preview"},
            find_hotels,
            check_room_availability,
            make_booking,
        ],
    )

    return agent


async def main():
    """Start Ayu — the smart travel assistant."""
    start_event_server(port=8091)

    if os.getenv("IDENTITY_ENDPOINT") or os.getenv("MSI_ENDPOINT"):
        credential = ManagedIdentityCredential()
    else:
        credential = DefaultAzureCredential()

    agent = create_ayu_agent()
    server = from_agent_framework(agent, credentials=credential)

    # Serve frontend
    from starlette.responses import FileResponse
    from starlette.routing import Route

    frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

    async def serve_index(request):
        return FileResponse(os.path.join(frontend_dir, "index.html"))

    server.app.routes.insert(0, Route("/", serve_index))

    logger.info(f"Starting Ayu travel assistant on port {os.getenv('PORT', '8088')}")
    logger.info("Events server on port 8091 (separate thread — never blocked)")
    await server.run_async(port=int(os.getenv("PORT", "8088")))


if __name__ == "__main__":
    asyncio.run(main())
