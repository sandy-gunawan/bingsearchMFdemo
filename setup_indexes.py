"""
Create Azure AI Search indexes and upload sample hotel data.
Uses Azure Identity (DefaultAzureCredential) - no shared keys.
"""
import json
import requests
import subprocess

SEARCH_ENDPOINT = "https://foundryiqdemo.search.windows.net"
API_VERSION = "2024-07-01"

def get_token():
    """Get Azure AD token for Azure Search."""
    result = subprocess.run(
        'az account get-access-token --resource https://search.azure.com --query accessToken -o tsv',
        capture_output=True, text=True, check=True, shell=True
    )
    return result.stdout.strip()

def create_index(token, index_name, fields):
    """Create a search index."""
    url = f"{SEARCH_ENDPOINT}/indexes/{index_name}?api-version={API_VERSION}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    body = {
        "name": index_name,
        "fields": fields,
        "corsOptions": {"allowedOrigins": ["*"]}
    }
    resp = requests.put(url, headers=headers, json=body)
    if resp.status_code in (200, 201):
        print(f"  Index '{index_name}' created successfully.")
    else:
        print(f"  Index '{index_name}' creation: {resp.status_code} - {resp.text}")
    return resp.status_code in (200, 201)

def upload_documents(token, index_name, documents):
    """Upload documents to a search index."""
    url = f"{SEARCH_ENDPOINT}/indexes/{index_name}/docs/index?api-version={API_VERSION}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    body = {
        "value": [{"@search.action": "upload", **doc} for doc in documents]
    }
    resp = requests.post(url, headers=headers, json=body)
    if resp.status_code in (200, 201):
        print(f"  Uploaded {len(documents)} documents to '{index_name}'.")
    else:
        print(f"  Upload to '{index_name}': {resp.status_code} - {resp.text}")

# ─── Index Definitions ───

hotels_fields = [
    {"name": "hotel_id", "type": "Edm.String", "key": True, "filterable": True},
    {"name": "name", "type": "Edm.String", "searchable": True, "filterable": True, "sortable": True},
    {"name": "city", "type": "Edm.String", "searchable": True, "filterable": True, "sortable": True},
    {"name": "country", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "stars", "type": "Edm.Int32", "filterable": True, "sortable": True},
    {"name": "description", "type": "Edm.String", "searchable": True},
    {"name": "amenities", "type": "Collection(Edm.String)", "searchable": True, "filterable": True},
    {"name": "room_types", "type": "Collection(Edm.String)", "searchable": True, "filterable": True},
    {"name": "address", "type": "Edm.String", "searchable": True},
    {"name": "phone", "type": "Edm.String"},
    {"name": "last_updated", "type": "Edm.String", "filterable": True}
]

pricing_fields = [
    {"name": "pricing_id", "type": "Edm.String", "key": True, "filterable": True},
    {"name": "hotel_id", "type": "Edm.String", "filterable": True},
    {"name": "hotel_name", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "room_type", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "price_per_night", "type": "Edm.Double", "filterable": True, "sortable": True},
    {"name": "currency", "type": "Edm.String", "filterable": True},
    {"name": "available_from", "type": "Edm.String", "filterable": True},
    {"name": "available_to", "type": "Edm.String", "filterable": True},
    {"name": "is_available", "type": "Edm.Boolean", "filterable": True},
    {"name": "promotion", "type": "Edm.String", "searchable": True},
    {"name": "last_updated", "type": "Edm.String", "filterable": True}
]

policy_fields = [
    {"name": "policy_id", "type": "Edm.String", "key": True, "filterable": True},
    {"name": "hotel_id", "type": "Edm.String", "filterable": True},
    {"name": "hotel_name", "type": "Edm.String", "searchable": True, "filterable": True},
    {"name": "cancellation_policy", "type": "Edm.String", "searchable": True},
    {"name": "refund_policy", "type": "Edm.String", "searchable": True},
    {"name": "payment_methods", "type": "Collection(Edm.String)", "searchable": True, "filterable": True},
    {"name": "check_in_time", "type": "Edm.String"},
    {"name": "check_out_time", "type": "Edm.String"},
    {"name": "pet_policy", "type": "Edm.String", "searchable": True},
    {"name": "smoking_policy", "type": "Edm.String", "searchable": True},
    {"name": "last_updated", "type": "Edm.String", "filterable": True}
]

# ─── Sample Data ───

hotels_data = [
    {
        "hotel_id": "HTL-001",
        "name": "Azure Bay Resort",
        "city": "Jakarta",
        "country": "Indonesia",
        "stars": 4,
        "description": "A beautiful 4-star resort in the heart of Jakarta with stunning bay views, modern amenities, and excellent service.",
        "amenities": ["pool", "wifi", "gym", "spa", "restaurant", "bar"],
        "room_types": ["standard", "deluxe", "suite"],
        "address": "Jl. Sudirman No. 88, Jakarta",
        "phone": "+62-21-555-0001",
        "last_updated": "2026-04-01"
    },
    {
        "hotel_id": "HTL-002",
        "name": "Bali Cloud Villa",
        "city": "Bali",
        "country": "Indonesia",
        "stars": 5,
        "description": "Luxury 5-star villa resort in Bali offering private pools, beachfront access, and world-class dining.",
        "amenities": ["pool", "wifi", "spa", "beach", "restaurant", "bar", "gym", "kids_club"],
        "room_types": ["villa", "presidential_suite", "garden_room"],
        "address": "Jl. Pantai Kuta No. 12, Bali",
        "phone": "+62-361-555-0002",
        "last_updated": "2026-04-01"
    },
    {
        "hotel_id": "HTL-003",
        "name": "Singapore City Inn",
        "city": "Singapore",
        "country": "Singapore",
        "stars": 3,
        "description": "Budget-friendly 3-star hotel in the CBD with easy MRT access, clean rooms, and complimentary breakfast.",
        "amenities": ["wifi", "breakfast", "laundry", "business_center"],
        "room_types": ["standard", "twin"],
        "address": "123 Orchard Road, Singapore",
        "phone": "+65-6555-0003",
        "last_updated": "2026-04-01"
    },
    {
        "hotel_id": "HTL-004",
        "name": "KL Skyline Hotel",
        "city": "Kuala Lumpur",
        "country": "Malaysia",
        "stars": 4,
        "description": "Modern 4-star hotel near Petronas Towers with rooftop infinity pool and panoramic city views.",
        "amenities": ["pool", "wifi", "gym", "restaurant", "rooftop_bar", "parking"],
        "room_types": ["standard", "deluxe", "executive"],
        "address": "Jalan Bukit Bintang 45, KL",
        "phone": "+60-3-555-0004",
        "last_updated": "2026-04-01"
    },
    {
        "hotel_id": "HTL-005",
        "name": "Bangkok Grand Palace Hotel",
        "city": "Bangkok",
        "country": "Thailand",
        "stars": 5,
        "description": "Elegant 5-star hotel near the Grand Palace with Thai-inspired decor, luxury spa, and Michelin-star restaurant.",
        "amenities": ["pool", "wifi", "spa", "restaurant", "bar", "gym", "concierge", "airport_shuttle"],
        "room_types": ["deluxe", "suite", "presidential_suite"],
        "address": "99 Rajdamnoen Klang Rd, Bangkok",
        "phone": "+66-2-555-0005",
        "last_updated": "2026-04-01"
    },
    {
        "hotel_id": "HTL-006",
        "name": "Jakarta Business Suites",
        "city": "Jakarta",
        "country": "Indonesia",
        "stars": 4,
        "description": "Premium business hotel in Jakarta's financial district with meeting rooms, executive lounge, and fast wifi.",
        "amenities": ["wifi", "gym", "business_center", "restaurant", "meeting_rooms", "parking"],
        "room_types": ["business", "executive", "suite"],
        "address": "Jl. Thamrin No. 55, Jakarta",
        "phone": "+62-21-555-0006",
        "last_updated": "2026-04-01"
    }
]

pricing_data = [
    {"pricing_id": "PRC-001", "hotel_id": "HTL-001", "hotel_name": "Azure Bay Resort", "room_type": "standard", "price_per_night": 120.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Early bird 10% off for stays in May", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-002", "hotel_id": "HTL-001", "hotel_name": "Azure Bay Resort", "room_type": "deluxe", "price_per_night": 180.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-003", "hotel_id": "HTL-001", "hotel_name": "Azure Bay Resort", "room_type": "suite", "price_per_night": 320.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-004", "hotel_id": "HTL-002", "hotel_name": "Bali Cloud Villa", "room_type": "garden_room", "price_per_night": 200.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Honeymoon package: free spa treatment", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-005", "hotel_id": "HTL-002", "hotel_name": "Bali Cloud Villa", "room_type": "villa", "price_per_night": 450.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-006", "hotel_id": "HTL-002", "hotel_name": "Bali Cloud Villa", "room_type": "presidential_suite", "price_per_night": 800.0, "currency": "USD", "available_from": "2026-04-15", "available_to": "2026-06-30", "is_available": True, "promotion": "20% off for 3+ night stays", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-007", "hotel_id": "HTL-003", "hotel_name": "Singapore City Inn", "room_type": "standard", "price_per_night": 85.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-008", "hotel_id": "HTL-003", "hotel_name": "Singapore City Inn", "room_type": "twin", "price_per_night": 95.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-05-31", "is_available": True, "promotion": "Stay 3 nights pay 2", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-009", "hotel_id": "HTL-004", "hotel_name": "KL Skyline Hotel", "room_type": "standard", "price_per_night": 110.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-010", "hotel_id": "HTL-004", "hotel_name": "KL Skyline Hotel", "room_type": "deluxe", "price_per_night": 160.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Free airport transfer", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-011", "hotel_id": "HTL-005", "hotel_name": "Bangkok Grand Palace Hotel", "room_type": "deluxe", "price_per_night": 250.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-012", "hotel_id": "HTL-005", "hotel_name": "Bangkok Grand Palace Hotel", "room_type": "suite", "price_per_night": 400.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Complimentary dinner for 2", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-013", "hotel_id": "HTL-006", "hotel_name": "Jakarta Business Suites", "room_type": "business", "price_per_night": 140.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "Corporate rate available", "last_updated": "2026-04-01"},
    {"pricing_id": "PRC-014", "hotel_id": "HTL-006", "hotel_name": "Jakarta Business Suites", "room_type": "executive", "price_per_night": 195.0, "currency": "USD", "available_from": "2026-04-01", "available_to": "2026-06-30", "is_available": True, "promotion": "", "last_updated": "2026-04-01"}
]

policy_data = [
    {"policy_id": "POL-001", "hotel_id": "HTL-001", "hotel_name": "Azure Bay Resort", "cancellation_policy": "Free cancellation up to 24 hours before check-in. Late cancellation incurs 1-night charge.", "refund_policy": "Full refund for cancellations made 24+ hours before check-in. No refund for no-shows.", "payment_methods": ["credit_card", "debit_card", "bank_transfer"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "Small pets allowed (under 10kg) with additional fee of $25/night.", "smoking_policy": "Non-smoking. Designated smoking areas available.", "last_updated": "2026-04-01"},
    {"policy_id": "POL-002", "hotel_id": "HTL-002", "hotel_name": "Bali Cloud Villa", "cancellation_policy": "Free cancellation up to 48 hours before check-in. Cancellations within 48 hours incur 50% charge.", "refund_policy": "Full refund for cancellations made 48+ hours before check-in. 50% refund for cancellations within 48 hours. No refund for no-shows.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "paypal"], "check_in_time": "15:00", "check_out_time": "11:00", "pet_policy": "No pets allowed.", "smoking_policy": "Non-smoking property.", "last_updated": "2026-04-01"},
    {"policy_id": "POL-003", "hotel_id": "HTL-003", "hotel_name": "Singapore City Inn", "cancellation_policy": "Free cancellation up to 24 hours before check-in. No-show charged at full rate.", "refund_policy": "Full refund for timely cancellations. No refund for no-shows.", "payment_methods": ["credit_card", "debit_card"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "No pets allowed.", "smoking_policy": "Strictly non-smoking.", "last_updated": "2026-04-01"},
    {"policy_id": "POL-004", "hotel_id": "HTL-004", "hotel_name": "KL Skyline Hotel", "cancellation_policy": "Free cancellation up to 24 hours before check-in. Late cancellation charged 1 night.", "refund_policy": "Full refund for cancellations 24+ hours before check-in.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "cash"], "check_in_time": "14:00", "check_out_time": "12:00", "pet_policy": "Pets not allowed.", "smoking_policy": "Non-smoking rooms. Smoking floors available on request.", "last_updated": "2026-04-01"},
    {"policy_id": "POL-005", "hotel_id": "HTL-005", "hotel_name": "Bangkok Grand Palace Hotel", "cancellation_policy": "Free cancellation up to 72 hours before check-in. Cancellations within 72 hours incur full charge.", "refund_policy": "Refund processed within 7-14 business days for eligible cancellations.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "paypal", "crypto"], "check_in_time": "15:00", "check_out_time": "11:00", "pet_policy": "Small pets allowed with prior arrangement. $50/night surcharge.", "smoking_policy": "Non-smoking. Cigar lounge available.", "last_updated": "2026-04-01"},
    {"policy_id": "POL-006", "hotel_id": "HTL-006", "hotel_name": "Jakarta Business Suites", "cancellation_policy": "Free cancellation up to 12 hours before check-in. Flexible corporate cancellation policies available.", "refund_policy": "Full refund for timely cancellations. Corporate accounts billed monthly.", "payment_methods": ["credit_card", "debit_card", "bank_transfer", "corporate_billing"], "check_in_time": "13:00", "check_out_time": "12:00", "pet_policy": "No pets allowed.", "smoking_policy": "Non-smoking. Smoking area on level 3.", "last_updated": "2026-04-01"}
]

def main():
    print("Getting Azure AD token for Azure Search...")
    token = get_token()
    
    print("\n1. Creating hotels-index...")
    create_index(token, "hotels-index", hotels_fields)
    upload_documents(token, "hotels-index", hotels_data)
    
    print("\n2. Creating pricing-availability-index...")
    create_index(token, "pricing-availability-index", pricing_fields)
    upload_documents(token, "pricing-availability-index", pricing_data)
    
    print("\n3. Creating policy-index...")
    create_index(token, "policy-index", policy_fields)
    upload_documents(token, "policy-index", policy_data)
    
    print("\nAll indexes created and populated!")

if __name__ == "__main__":
    main()
