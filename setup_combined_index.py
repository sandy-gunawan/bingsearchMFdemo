"""
Create hotel-data-index with 12 hotels, full pricing, policies, and Jakarta conference-area hotels.
Uses Azure Identity (DefaultAzureCredential) - no shared keys.
"""
import requests
import subprocess

SEARCH_ENDPOINT = "https://foundryiqdemo.search.windows.net"
API_VERSION = "2024-07-01"

def get_token():
    result = subprocess.run(
        'az account get-access-token --resource https://search.azure.com --query accessToken -o tsv',
        capture_output=True, text=True, check=True, shell=True
    )
    return result.stdout.strip()

def delete_index(token, index_name):
    url = f"{SEARCH_ENDPOINT}/indexes/{index_name}?api-version={API_VERSION}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(url, headers=headers)
    print(f"  Delete '{index_name}': {resp.status_code}")

def create_index(token, index_name, fields):
    url = f"{SEARCH_ENDPOINT}/indexes/{index_name}?api-version={API_VERSION}"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    body = {"name": index_name, "fields": fields, "corsOptions": {"allowedOrigins": ["*"]}}
    resp = requests.put(url, headers=headers, json=body)
    print(f"  Create '{index_name}': {resp.status_code}")
    return resp.status_code in (200, 201)

def upload_documents(token, index_name, documents):
    url = f"{SEARCH_ENDPOINT}/indexes/{index_name}/docs/index?api-version={API_VERSION}"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    body = {"value": [{"@search.action": "upload", **doc} for doc in documents]}
    resp = requests.post(url, headers=headers, json=body)
    print(f"  Uploaded {len(documents)} docs to '{index_name}': {resp.status_code}")

# Combined index schema
combined_fields = [
    {"name": "id", "type": "Edm.String", "key": True, "filterable": True},
    {"name": "doc_type", "type": "Edm.String", "filterable": True, "searchable": True},
    {"name": "hotel_id", "type": "Edm.String", "filterable": True, "searchable": True},
    {"name": "hotel_name", "type": "Edm.String", "searchable": True, "filterable": True, "sortable": True},
    {"name": "city", "type": "Edm.String", "searchable": True, "filterable": True, "sortable": True},
    {"name": "area", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "country", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "stars", "type": "Edm.Int32", "filterable": True, "sortable": True},
    {"name": "description", "type": "Edm.String", "searchable": True},
    {"name": "amenities", "type": "Collection(Edm.String)", "searchable": True, "filterable": True},
    {"name": "room_types", "type": "Collection(Edm.String)", "searchable": True, "filterable": True},
    {"name": "address", "type": "Edm.String", "searchable": True},
    {"name": "phone", "type": "Edm.String"},
    {"name": "nearby_landmarks", "type": "Edm.String", "searchable": True},
    {"name": "room_type", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "price_per_night", "type": "Edm.Double", "filterable": True, "sortable": True},
    {"name": "currency", "type": "Edm.String", "filterable": True},
    {"name": "available_from", "type": "Edm.String", "filterable": True},
    {"name": "available_to", "type": "Edm.String", "filterable": True},
    {"name": "is_available", "type": "Edm.Boolean", "filterable": True},
    {"name": "promotion", "type": "Edm.String", "searchable": True},
    {"name": "cancellation_policy", "type": "Edm.String", "searchable": True},
    {"name": "refund_policy", "type": "Edm.String", "searchable": True},
    {"name": "payment_methods", "type": "Collection(Edm.String)", "searchable": True, "filterable": True},
    {"name": "check_in_time", "type": "Edm.String"},
    {"name": "check_out_time", "type": "Edm.String"},
    {"name": "pet_policy", "type": "Edm.String", "searchable": True},
    {"name": "smoking_policy", "type": "Edm.String", "searchable": True},
    {"name": "last_updated", "type": "Edm.String", "filterable": True},
]

# ─── 12 Hotels: Jakarta (5), Bali (2), Singapore (2), KL (1), Bangkok (2) ───
hotels = [
    # Jakarta - Senayan/SCBD area (conference area)
    {"id": "hotel-HTL001", "doc_type": "hotel", "hotel_id": "HTL-001", "hotel_name": "Senayan Grand Hotel", "city": "Jakarta", "area": "Senayan", "country": "Indonesia", "stars": 5, "description": "Luxury 5-star hotel directly connected to Jakarta Convention Center (JCC) via covered walkway. Features 350 rooms, 12 meeting rooms, a grand ballroom seating 1500, executive lounge, and full business center. The hotel's dedicated conference concierge helps guests coordinate event logistics.", "amenities": ["pool", "wifi", "gym", "spa", "restaurant", "bar", "meeting_rooms", "business_center", "ballroom", "executive_lounge", "concierge", "airport_shuttle", "valet_parking"], "room_types": ["deluxe", "executive", "suite", "presidential_suite"], "address": "Jl. Asia Afrika Senayan, Jakarta 10270", "phone": "+62-21-572-0001", "nearby_landmarks": "Jakarta Convention Center (JCC) - connected, Gelora Bung Karno Stadium - 200m, Senayan City Mall - 300m, Plaza Senayan - 400m", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL002", "doc_type": "hotel", "hotel_id": "HTL-002", "hotel_name": "SCBD Business Hotel", "city": "Jakarta", "area": "SCBD", "country": "Indonesia", "stars": 4, "description": "Modern 4-star business hotel in the heart of SCBD (Sudirman Central Business District). 200 rooms with high-speed fiber internet, 6 meeting rooms with video conferencing, rooftop pool with city skyline views. Walking distance to Pacific Place Mall and major corporate offices.", "amenities": ["pool", "wifi", "gym", "restaurant", "meeting_rooms", "business_center", "parking", "rooftop_bar", "video_conferencing"], "room_types": ["standard", "deluxe", "business", "suite"], "address": "Jl. Jend. Sudirman Kav 52-53, SCBD, Jakarta 12190", "phone": "+62-21-515-0002", "nearby_landmarks": "Pacific Place Mall - 100m, Indonesia Stock Exchange - 300m, Sudirman MRT Station - 500m", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL003", "doc_type": "hotel", "hotel_id": "HTL-003", "hotel_name": "Thamrin City Inn", "city": "Jakarta", "area": "Thamrin", "country": "Indonesia", "stars": 3, "description": "Affordable 3-star hotel on Jl. Thamrin, Jakarta's main boulevard. 120 clean rooms with free breakfast and wifi. Easy access to Bundaran HI MRT station. Great for budget-conscious business travelers and tourists.", "amenities": ["wifi", "breakfast", "laundry", "parking", "shuttle_bus"], "room_types": ["standard", "twin", "family"], "address": "Jl. MH Thamrin No. 28, Jakarta 10340", "phone": "+62-21-390-0003", "nearby_landmarks": "Bundaran HI MRT - 200m, Grand Indonesia Mall - 400m, National Monument (Monas) - 1km", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL004", "doc_type": "hotel", "hotel_id": "HTL-004", "hotel_name": "Azure Bay Resort", "city": "Jakarta", "area": "Ancol", "country": "Indonesia", "stars": 4, "description": "Beachfront 4-star resort in Ancol, North Jakarta. Features a stunning bay-view infinity pool, private beach, water sports center, and family-friendly facilities. 180 rooms with balconies overlooking Jakarta Bay.", "amenities": ["pool", "wifi", "gym", "spa", "restaurant", "bar", "beach", "kids_club", "water_sports", "parking"], "room_types": ["standard", "deluxe", "suite", "family_room"], "address": "Jl. Lodan Timur No. 7, Ancol, Jakarta 14430", "phone": "+62-21-640-0004", "nearby_landmarks": "Ancol Dreamland - 100m, Dunia Fantasi - 500m, Sea World - 300m", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL005", "doc_type": "hotel", "hotel_id": "HTL-005", "hotel_name": "Jakarta Business Suites", "city": "Jakarta", "area": "Kuningan", "country": "Indonesia", "stars": 4, "description": "Premium all-suite business hotel in Kuningan Embassy district. 150 spacious suites with separate living areas, kitchenettes, and dedicated work desks. 8 meeting rooms, executive lounge with complimentary evening cocktails, and 24/7 business center.", "amenities": ["wifi", "gym", "business_center", "restaurant", "meeting_rooms", "parking", "executive_lounge", "kitchenette", "laundry", "airport_shuttle"], "room_types": ["business_suite", "executive_suite", "presidential_suite"], "address": "Jl. HR Rasuna Said Kav C-11, Kuningan, Jakarta 12940", "phone": "+62-21-525-0005", "nearby_landmarks": "Mega Kuningan Business District - 200m, Kota Kasablanka Mall - 500m, Kuningan City Mall - 300m", "last_updated": "2026-04-10"},
    # Bali
    {"id": "hotel-HTL006", "doc_type": "hotel", "hotel_id": "HTL-006", "hotel_name": "Bali Cloud Villa", "city": "Bali", "area": "Seminyak", "country": "Indonesia", "stars": 5, "description": "Luxury 5-star villa resort in Seminyak featuring private pools, beachfront access, and world-class dining. Each villa has its own infinity pool, outdoor shower, and butler service. Award-winning spa and 3 restaurants including a beachfront seafood grill.", "amenities": ["pool", "wifi", "spa", "beach", "restaurant", "bar", "gym", "kids_club", "butler_service", "private_pool", "yoga_studio"], "room_types": ["garden_villa", "pool_villa", "beachfront_villa", "presidential_villa"], "address": "Jl. Kayu Aya No. 88, Seminyak, Bali", "phone": "+62-361-730-0006", "nearby_landmarks": "Seminyak Beach - 50m, Potato Head Beach Club - 500m, Ku De Ta - 300m", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL007", "doc_type": "hotel", "hotel_id": "HTL-007", "hotel_name": "Ubud Jungle Retreat", "city": "Bali", "area": "Ubud", "country": "Indonesia", "stars": 4, "description": "Eco-friendly 4-star retreat nestled in Ubud's rice terraces and tropical jungle. 60 rooms with jungle or rice paddy views. Features a stunning infinity pool overlooking the valley, organic restaurant, yoga pavilion, and traditional Balinese cooking classes.", "amenities": ["pool", "wifi", "spa", "restaurant", "yoga_studio", "cooking_class", "cycling", "hiking_trails"], "room_types": ["garden_room", "deluxe", "jungle_suite", "treehouse"], "address": "Jl. Raya Tegallalang, Ubud, Bali", "phone": "+62-361-975-0007", "nearby_landmarks": "Tegallalang Rice Terrace - 200m, Ubud Monkey Forest - 3km, Ubud Royal Palace - 4km", "last_updated": "2026-04-10"},
    # Singapore
    {"id": "hotel-HTL008", "doc_type": "hotel", "hotel_id": "HTL-008", "hotel_name": "Singapore Marina Hotel", "city": "Singapore", "area": "Marina Bay", "country": "Singapore", "stars": 5, "description": "Five-star hotel overlooking Marina Bay with spectacular views of the Singapore skyline. 500 rooms, rooftop infinity pool, 5 restaurants, luxury spa, and direct access to Marina Bay Sands Expo via underground walkway. The premier choice for business conferences.", "amenities": ["pool", "wifi", "gym", "spa", "restaurant", "bar", "meeting_rooms", "business_center", "concierge", "rooftop_pool", "underground_parking"], "room_types": ["deluxe", "premier", "suite", "presidential_suite"], "address": "10 Bayfront Avenue, Singapore 018956", "phone": "+65-6688-0008", "nearby_landmarks": "Marina Bay Sands Expo - connected, Gardens by the Bay - 300m, ArtScience Museum - 200m, Merlion Park - 800m", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL009", "doc_type": "hotel", "hotel_id": "HTL-009", "hotel_name": "Orchard Budget Inn", "city": "Singapore", "area": "Orchard", "country": "Singapore", "stars": 3, "description": "Budget-friendly 3-star hotel on Orchard Road, Singapore's premier shopping belt. 100 clean modern rooms with complimentary breakfast. Steps from Orchard MRT station and surrounded by malls and restaurants.", "amenities": ["wifi", "breakfast", "laundry", "business_center"], "room_types": ["standard", "twin", "triple"], "address": "123 Orchard Road, Singapore 238851", "phone": "+65-6555-0009", "nearby_landmarks": "Orchard MRT - 100m, ION Orchard - 200m, Takashimaya - 300m", "last_updated": "2026-04-10"},
    # Kuala Lumpur
    {"id": "hotel-HTL010", "doc_type": "hotel", "hotel_id": "HTL-010", "hotel_name": "KL Skyline Hotel", "city": "Kuala Lumpur", "area": "KLCC", "country": "Malaysia", "stars": 4, "description": "Modern 4-star hotel near Petronas Twin Towers with stunning KLCC park views. Rooftop infinity pool, 4 restaurants, and Sky Lounge bar. Walking distance to Suria KLCC mall and convention center. Popular with both business and leisure travelers.", "amenities": ["pool", "wifi", "gym", "restaurant", "rooftop_bar", "parking", "spa", "meeting_rooms"], "room_types": ["standard", "deluxe", "executive", "sky_suite"], "address": "Jalan Bukit Bintang 45, KL 50200", "phone": "+60-3-2171-0010", "nearby_landmarks": "Petronas Twin Towers - 500m, KLCC Convention Centre - 600m, Suria KLCC - 500m, Bukit Bintang MRT - 200m", "last_updated": "2026-04-10"},
    # Bangkok
    {"id": "hotel-HTL011", "doc_type": "hotel", "hotel_id": "HTL-011", "hotel_name": "Bangkok Grand Palace Hotel", "city": "Bangkok", "area": "Riverside", "country": "Thailand", "stars": 5, "description": "Elegant 5-star riverside hotel with Thai-inspired architecture and decor. Features a Michelin-star Thai restaurant, luxury riverside spa with traditional treatments, infinity pool overlooking Chao Phraya River, and complimentary evening river cruise.", "amenities": ["pool", "wifi", "spa", "restaurant", "bar", "gym", "concierge", "airport_shuttle", "river_cruise", "cooking_class"], "room_types": ["deluxe", "river_view_suite", "presidential_suite"], "address": "99 Charoen Nakhon Road, Bangkok 10600", "phone": "+66-2-442-0011", "nearby_landmarks": "ICONSIAM Mall - 100m, Taksin BTS - 300m, Wat Arun - by boat 10min, Grand Palace - by boat 15min", "last_updated": "2026-04-10"},
    {"id": "hotel-HTL012", "doc_type": "hotel", "hotel_id": "HTL-012", "hotel_name": "Sukhumvit Boutique Hotel", "city": "Bangkok", "area": "Sukhumvit", "country": "Thailand", "stars": 3, "description": "Stylish boutique hotel on Sukhumvit Soi 24, one of Bangkok's trendiest neighborhoods. 80 rooms with modern Thai decor, rooftop bar with city views, and complimentary tuk-tuk service to nearby BTS station. Surrounded by restaurants, bars, and night markets.", "amenities": ["wifi", "breakfast", "rooftop_bar", "tuk_tuk_service", "laundry"], "room_types": ["standard", "deluxe", "junior_suite"], "address": "Sukhumvit Soi 24, Bangkok 10110", "phone": "+66-2-261-0012", "nearby_landmarks": "Phrom Phong BTS - 400m, Emporium Mall - 500m, Benjakitti Park - 300m", "last_updated": "2026-04-10"},
]

# ─── Pricing: Complete room pricing for all hotels, May-June 2026 ───
pricing = [
    # HTL-001 Senayan Grand Hotel (5-star, conference)
    {"id": "price-001a", "doc_type": "pricing", "hotel_id": "HTL-001", "hotel_name": "Senayan Grand Hotel", "room_type": "deluxe", "price_per_night": 185.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Tech conference special: 15% off + free meeting room (4hrs)", "last_updated": "2026-04-10"},
    {"id": "price-001b", "doc_type": "pricing", "hotel_id": "HTL-001", "hotel_name": "Senayan Grand Hotel", "room_type": "executive", "price_per_night": 260.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Executive: includes lounge access + airport transfer", "last_updated": "2026-04-10"},
    {"id": "price-001c", "doc_type": "pricing", "hotel_id": "HTL-001", "hotel_name": "Senayan Grand Hotel", "room_type": "suite", "price_per_night": 420.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    # HTL-002 SCBD Business Hotel (4-star)
    {"id": "price-002a", "doc_type": "pricing", "hotel_id": "HTL-002", "hotel_name": "SCBD Business Hotel", "room_type": "standard", "price_per_night": 95.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Stay 3 nights pay 2 in May", "last_updated": "2026-04-10"},
    {"id": "price-002b", "doc_type": "pricing", "hotel_id": "HTL-002", "hotel_name": "SCBD Business Hotel", "room_type": "business", "price_per_night": 145.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Corporate rate: free video conferencing room", "last_updated": "2026-04-10"},
    {"id": "price-002c", "doc_type": "pricing", "hotel_id": "HTL-002", "hotel_name": "SCBD Business Hotel", "room_type": "suite", "price_per_night": 220.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    # HTL-003 Thamrin City Inn (3-star budget)
    {"id": "price-003a", "doc_type": "pricing", "hotel_id": "HTL-003", "hotel_name": "Thamrin City Inn", "room_type": "standard", "price_per_night": 45.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Early bird: book 14 days ahead save 10%", "last_updated": "2026-04-10"},
    {"id": "price-003b", "doc_type": "pricing", "hotel_id": "HTL-003", "hotel_name": "Thamrin City Inn", "room_type": "twin", "price_per_night": 55.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    # HTL-004 Azure Bay Resort (4-star beach)
    {"id": "price-004a", "doc_type": "pricing", "hotel_id": "HTL-004", "hotel_name": "Azure Bay Resort", "room_type": "standard", "price_per_night": 120.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "May special: free water sports pass", "last_updated": "2026-04-10"},
    {"id": "price-004b", "doc_type": "pricing", "hotel_id": "HTL-004", "hotel_name": "Azure Bay Resort", "room_type": "deluxe", "price_per_night": 175.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    {"id": "price-004c", "doc_type": "pricing", "hotel_id": "HTL-004", "hotel_name": "Azure Bay Resort", "room_type": "suite", "price_per_night": 310.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Suite upgrade: complimentary dinner for 2", "last_updated": "2026-04-10"},
    # HTL-005 Jakarta Business Suites (4-star)
    {"id": "price-005a", "doc_type": "pricing", "hotel_id": "HTL-005", "hotel_name": "Jakarta Business Suites", "room_type": "business_suite", "price_per_night": 140.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Corporate rate available on request", "last_updated": "2026-04-10"},
    {"id": "price-005b", "doc_type": "pricing", "hotel_id": "HTL-005", "hotel_name": "Jakarta Business Suites", "room_type": "executive_suite", "price_per_night": 195.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "May promo: free airport transfer + late checkout", "last_updated": "2026-04-10"},
    # HTL-006 Bali Cloud Villa (5-star)
    {"id": "price-006a", "doc_type": "pricing", "hotel_id": "HTL-006", "hotel_name": "Bali Cloud Villa", "room_type": "garden_villa", "price_per_night": 280.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Honeymoon package: free spa treatment + dinner", "last_updated": "2026-04-10"},
    {"id": "price-006b", "doc_type": "pricing", "hotel_id": "HTL-006", "hotel_name": "Bali Cloud Villa", "room_type": "pool_villa", "price_per_night": 450.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    {"id": "price-006c", "doc_type": "pricing", "hotel_id": "HTL-006", "hotel_name": "Bali Cloud Villa", "room_type": "beachfront_villa", "price_per_night": 680.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "20% off for 3+ night stays", "last_updated": "2026-04-10"},
    # HTL-007 Ubud Jungle Retreat (4-star)
    {"id": "price-007a", "doc_type": "pricing", "hotel_id": "HTL-007", "hotel_name": "Ubud Jungle Retreat", "room_type": "garden_room", "price_per_night": 110.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Wellness package: free yoga + cooking class", "last_updated": "2026-04-10"},
    {"id": "price-007b", "doc_type": "pricing", "hotel_id": "HTL-007", "hotel_name": "Ubud Jungle Retreat", "room_type": "jungle_suite", "price_per_night": 195.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    {"id": "price-007c", "doc_type": "pricing", "hotel_id": "HTL-007", "hotel_name": "Ubud Jungle Retreat", "room_type": "treehouse", "price_per_night": 250.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Treehouse experience: includes private dinner in the jungle", "last_updated": "2026-04-10"},
    # HTL-008 Singapore Marina Hotel (5-star)
    {"id": "price-008a", "doc_type": "pricing", "hotel_id": "HTL-008", "hotel_name": "Singapore Marina Hotel", "room_type": "deluxe", "price_per_night": 320.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    {"id": "price-008b", "doc_type": "pricing", "hotel_id": "HTL-008", "hotel_name": "Singapore Marina Hotel", "room_type": "premier", "price_per_night": 420.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Business plus: free meeting room + breakfast", "last_updated": "2026-04-10"},
    # HTL-009 Orchard Budget Inn (3-star)
    {"id": "price-009a", "doc_type": "pricing", "hotel_id": "HTL-009", "hotel_name": "Orchard Budget Inn", "room_type": "standard", "price_per_night": 89.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Stay 3 nights pay 2", "last_updated": "2026-04-10"},
    # HTL-010 KL Skyline Hotel (4-star)
    {"id": "price-010a", "doc_type": "pricing", "hotel_id": "HTL-010", "hotel_name": "KL Skyline Hotel", "room_type": "standard", "price_per_night": 105.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    {"id": "price-010b", "doc_type": "pricing", "hotel_id": "HTL-010", "hotel_name": "KL Skyline Hotel", "room_type": "executive", "price_per_night": 170.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Free airport transfer for executive rooms", "last_updated": "2026-04-10"},
    # HTL-011 Bangkok Grand Palace Hotel (5-star)
    {"id": "price-011a", "doc_type": "pricing", "hotel_id": "HTL-011", "hotel_name": "Bangkok Grand Palace Hotel", "room_type": "deluxe", "price_per_night": 245.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Dinner cruise included with 2+ night stay", "last_updated": "2026-04-10"},
    {"id": "price-011b", "doc_type": "pricing", "hotel_id": "HTL-011", "hotel_name": "Bangkok Grand Palace Hotel", "room_type": "river_view_suite", "price_per_night": 395.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
    # HTL-012 Sukhumvit Boutique Hotel (3-star)
    {"id": "price-012a", "doc_type": "pricing", "hotel_id": "HTL-012", "hotel_name": "Sukhumvit Boutique Hotel", "room_type": "standard", "price_per_night": 65.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Free rooftop cocktail on first night", "last_updated": "2026-04-10"},
    {"id": "price-012b", "doc_type": "pricing", "hotel_id": "HTL-012", "hotel_name": "Sukhumvit Boutique Hotel", "room_type": "junior_suite", "price_per_night": 95.0, "currency": "USD", "available_from": "2026-05-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-10"},
]

# ─── Policies for all 12 hotels ───
policies = [
    {"id": "policy-POL001", "doc_type": "policy", "hotel_id": "HTL-001", "hotel_name": "Senayan Grand Hotel", "cancellation_policy": "Free cancellation up to 48 hours before check-in. Cancellations within 48 hours incur 1-night charge. Conference group bookings: 7-day cancellation policy.", "refund_policy": "Full refund for timely cancellations. Conference bookings: 50% refund within 7 days.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "corporate_billing"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "No pets allowed.", "smoking_policy": "Non-smoking. Designated areas on level 2.", "last_updated": "2026-04-10"},
    {"id": "policy-POL002", "doc_type": "policy", "hotel_id": "HTL-002", "hotel_name": "SCBD Business Hotel", "cancellation_policy": "Free cancellation up to 24 hours before check-in. Late cancellation: 1-night charge.", "refund_policy": "Full refund for cancellations 24+ hours before.", "payment_methods": ["credit_card", "debit_card", "bank_transfer"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking.", "last_updated": "2026-04-10"},
    {"id": "policy-POL003", "doc_type": "policy", "hotel_id": "HTL-003", "hotel_name": "Thamrin City Inn", "cancellation_policy": "Free cancellation up to 24 hours before check-in.", "refund_policy": "Full refund for timely cancellations.", "payment_methods": ["credit_card", "debit_card"], "check_in_time": "14:00", "check_out_time": "11:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking.", "last_updated": "2026-04-10"},
    {"id": "policy-POL004", "doc_type": "policy", "hotel_id": "HTL-004", "hotel_name": "Azure Bay Resort", "cancellation_policy": "Free cancellation up to 24 hours before check-in. No-show: full charge.", "refund_policy": "Full refund for cancellations 24+ hours before.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "cash"], "check_in_time": "15:00", "check_out_time": "12:00", "pet_policy": "Small pets allowed (under 10kg), $25/night surcharge.", "smoking_policy": "Non-smoking rooms. Outdoor smoking areas.", "last_updated": "2026-04-10"},
    {"id": "policy-POL005", "doc_type": "policy", "hotel_id": "HTL-005", "hotel_name": "Jakarta Business Suites", "cancellation_policy": "Free cancellation up to 12 hours before check-in. Flexible corporate policies.", "refund_policy": "Full refund for timely cancellations. Corporate: monthly billing.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "corporate_billing"], "check_in_time": "13:00", "check_out_time": "12:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking. Smoking lounge on level 3.", "last_updated": "2026-04-10"},
    {"id": "policy-POL006", "doc_type": "policy", "hotel_id": "HTL-006", "hotel_name": "Bali Cloud Villa", "cancellation_policy": "Free cancellation up to 72 hours before check-in. Within 72 hours: 50% charge.", "refund_policy": "Full refund 72+ hours. 50% refund within 72 hours. No refund for no-shows.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "paypal"], "check_in_time": "15:00", "check_out_time": "11:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking property.", "last_updated": "2026-04-10"},
    {"id": "policy-POL007", "doc_type": "policy", "hotel_id": "HTL-007", "hotel_name": "Ubud Jungle Retreat", "cancellation_policy": "Free cancellation up to 48 hours before check-in.", "refund_policy": "Full refund for timely cancellations.", "payment_methods": ["credit_card", "debit_card", "bank_transfer"], "check_in_time": "14:00", "check_out_time": "11:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking.", "last_updated": "2026-04-10"},
    {"id": "policy-POL008", "doc_type": "policy", "hotel_id": "HTL-008", "hotel_name": "Singapore Marina Hotel", "cancellation_policy": "Free cancellation up to 48 hours before check-in. Within 48 hours: full charge.", "refund_policy": "Full refund 48+ hours. No refund within 48 hours.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "paypal", "apple_pay"], "check_in_time": "15:00", "check_out_time": "11:00", "pet_policy": "No pets.", "smoking_policy": "Strictly non-smoking.", "last_updated": "2026-04-10"},
    {"id": "policy-POL009", "doc_type": "policy", "hotel_id": "HTL-009", "hotel_name": "Orchard Budget Inn", "cancellation_policy": "Free cancellation up to 24 hours before.", "refund_policy": "Full refund for timely cancellations.", "payment_methods": ["credit_card", "debit_card"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking.", "last_updated": "2026-04-10"},
    {"id": "policy-POL010", "doc_type": "policy", "hotel_id": "HTL-010", "hotel_name": "KL Skyline Hotel", "cancellation_policy": "Free cancellation up to 24 hours before check-in.", "refund_policy": "Full refund for cancellations 24+ hours.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "cash"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "No pets.", "smoking_policy": "Smoking floors available on request.", "last_updated": "2026-04-10"},
    {"id": "policy-POL011", "doc_type": "policy", "hotel_id": "HTL-011", "hotel_name": "Bangkok Grand Palace Hotel", "cancellation_policy": "Free cancellation up to 72 hours before. Within 72 hours: full charge.", "refund_policy": "Refund within 7-14 business days.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "paypal"], "check_in_time": "15:00", "check_out_time": "11:00", "pet_policy": "Small pets with prior arrangement, $50/night.", "smoking_policy": "Non-smoking. Cigar lounge available.", "last_updated": "2026-04-10"},
    {"id": "policy-POL012", "doc_type": "policy", "hotel_id": "HTL-012", "hotel_name": "Sukhumvit Boutique Hotel", "cancellation_policy": "Free cancellation up to 24 hours before.", "refund_policy": "Full refund for timely cancellations.", "payment_methods": ["credit_card", "debit_card"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "No pets.", "smoking_policy": "Non-smoking. Rooftop smoking area.", "last_updated": "2026-04-10"},
]

combined_data = hotels + pricing + policies

def main():
    print("Getting Azure AD token...")
    token = get_token()

    print("Deleting old index...")
    delete_index(token, "hotel-data-index")

    print("Creating hotel-data-index with 12 hotels, pricing, policies...")
    create_index(token, "hotel-data-index", combined_fields)

    print(f"Uploading {len(combined_data)} documents...")
    # Upload in batches of 32
    for i in range(0, len(combined_data), 32):
        batch = combined_data[i:i+32]
        upload_documents(token, "hotel-data-index", batch)

    print(f"Done! {len(hotels)} hotels, {len(pricing)} pricing docs, {len(policies)} policy docs = {len(combined_data)} total")

if __name__ == "__main__":
    main()
