"""
Company Travel Policy — grounded data for PolicyAgent reasoning.
PolicyAgent uses this to INTERPRET compliance, not just check limits.
"""

TRAVEL_POLICY = """
COMPANY TRAVEL POLICY — TechCorp Indonesia (Effective January 1, 2026)

1. GENERAL RULES
   - All business travel must have a clear business purpose
   - Trips must be booked at least 5 business days in advance (exceptions for emergencies)
   - Maximum trip duration: 7 days domestic, 14 days international
   - All expenses must be submitted within 14 days of return

2. HOTEL POLICY
   Tier 1 cities (Jakarta, Singapore, Tokyo, Sydney): max $200/night
   Tier 2 cities (Bali, Bangkok, Kuala Lumpur, Ho Chi Minh): max $150/night
   Tier 3 cities (other): max $100/night

   EXCEPTIONS:
   - Conference/event venue hotels: up to 120% of limit if hotel is within 1km of venue
   - Client-requested hotels: up to 150% of limit with manager approval
   - No luxury suites unless VP-level or above
   - Government rate or corporate rate must be used when available

3. FLIGHT POLICY
   Domestic flights: Economy class only
   International flights under 6 hours: Economy class
   International flights 6+ hours: Premium Economy allowed
   Business class: VP-level and above, or flights over 12 hours with manager approval

4. MEAL ALLOWANCE (per day)
   Tier 1 cities: $75/day
   Tier 2 cities: $50/day
   Tier 3 cities: $35/day
   Alcohol: NOT reimbursable

5. TRANSPORTATION
   Airport transfers: Taxi/ride-share allowed
   Daily transport: Public transit preferred, taxi/ride-share allowed for safety/efficiency
   Rental cars: Only when public transit is impractical, requires pre-approval
   Personal vehicle: $0.58/km reimbursement

6. APPROVAL REQUIREMENTS
   Trip cost < $500: Self-approved (notify manager)
   Trip cost $500-$2,000: Manager approval required
   Trip cost $2,000-$5,000: Director approval required
   Trip cost > $5,000: VP approval required

7. CONFERENCE/EVENT TRAVEL
   - Registration fees: Covered if relevant to role
   - Early bird registration: Encouraged (must book within 2 weeks of announcement)
   - Conference hotels: May exceed standard hotel limit by 20% if venue hotel
   - Networking dinners: Covered up to meal allowance + 50%

8. CANCELLATION & CHANGES
   - Refundable bookings preferred when available
   - Non-refundable bookings allowed if savings > 20% vs refundable
   - Cancellation penalties: Covered if business reason (not personal)

9. SAFETY & INSURANCE
   - Travel insurance: Mandatory for international trips
   - High-risk destinations: Require security briefing + VP approval
   - Medical emergencies: Fully covered, no approval needed

10. SUSTAINABILITY
    - Direct flights preferred over connections (time + carbon)
    - Hotels with green certification: Preferred
    - Ride-sharing: Encouraged over solo taxi
"""


def get_city_tier(city: str) -> int:
    """Return the tier of a city for policy purposes."""
    tier1 = ["jakarta", "singapore", "tokyo", "sydney", "hong kong", "shanghai"]
    tier2 = ["bali", "bangkok", "kuala lumpur", "ho chi minh", "manila", "hanoi"]
    city_lower = city.lower()
    if city_lower in tier1:
        return 1
    elif city_lower in tier2:
        return 2
    return 3


def get_hotel_limit(city: str) -> float:
    """Return max hotel rate for a city."""
    tier = get_city_tier(city)
    return {1: 200, 2: 150, 3: 100}[tier]


def get_meal_allowance(city: str) -> float:
    """Return daily meal allowance for a city."""
    tier = get_city_tier(city)
    return {1: 75, 2: 50, 3: 35}[tier]
