import requests, json, time

def test(name, query):
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"Query: {query}")
    t = time.time()
    r = requests.post("http://localhost:8088/responses", json={"input": query, "stream": False}, timeout=300)
    el = time.time() - t
    print(f"Status: {r.status_code} | Time: {el:.1f}s")
    data = r.json()
    tools = []
    for item in data.get("output", []):
        if item.get("type") == "function_call":
            tools.append(item["name"])
            print(f"  TOOL: {item['name']}({item.get('arguments','')[:60]})")
        if item.get("type") == "message" and item.get("role") == "assistant":
            for c in item.get("content", []):
                if c.get("type") == "output_text":
                    print(f"  RESPONSE ({len(c['text'])} chars):")
                    print(f"  {c['text'][:300]}")
    if not tools:
        print("  (No tools called - direct response)")
    return el

# Test 1: Simple chat (should be FAST - no tools)
t1 = test("Simple greeting (expect: fast, no tools)", "Hi!")

# Test 2: Destination (should call search_web_events)
t2 = test("Jakarta events (expect: search_web_events)", "I'm going to Jakarta next week, what's interesting?")

# Test 3: Hotels (should call find_hotels)
t3 = test("Hotel search (expect: find_hotels)", "Find me hotels in Jakarta under $150 with pool")

# Test 4: Booking
t4 = test("Book hotel (expect: check + book)", "Book SCBD Business Hotel, standard room, May 20-22, guest John Smith")

print(f"\n{'='*60}")
print(f"TIMING SUMMARY:")
print(f"  Simple chat: {t1:.1f}s")
print(f"  Web search:  {t2:.1f}s")
print(f"  Hotel search: {t3:.1f}s")
print(f"  Booking:     {t4:.1f}s")
