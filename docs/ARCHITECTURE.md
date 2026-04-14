# Hotel Booking AI — Architecture & Agentic Patterns Documentation

## Table of Contents
1. [System Overview](#1-system-overview)
2. [Current Architecture — Agentic / Orchestrator Pattern](#2-current-architecture)
3. [What is an Agent vs a Tool?](#3-agent-vs-tool)
4. [Three Agentic Patterns Explained](#4-three-patterns)
5. [Pattern Comparison Using This Use Case](#5-pattern-comparison)
6. [Component Details](#6-component-details)
7. [Conversation Flow Example](#7-conversation-flow)
8. [Technology Stack](#8-technology-stack)
9. [FAQ](#9-faq)

---

## 1. System Overview

A travel assistant chatbot ("Ayu") that helps users:
- Discover events in a destination city (via Bing web search)
- Find hotels with real prices (via Azure AI Search grounded data)
- Compare and recommend hotels
- Book hotel reservations

**Built with:**
- Microsoft Agent Framework (`agent-framework-azure-ai`)
- Azure AI Foundry (GPT-4.1 for Ayu agent, GPT-5 available for reasoning)
- Azure AI Search (52 documents: 12 hotels, 28 pricing, 12 policies)
- Managed Identity authentication (no shared keys)
- Dual-server architecture: agent on port 8088, events on port 8091
- Split-layout frontend: chat LEFT, animated flow diagram + activity log RIGHT

---

## 2. Current Architecture — Agentic / Orchestrator Pattern

```
                    ┌─────────────────────────────┐
                    │      Ayu (GPT-4.1)          │
   User ──────────>│  1 Brain, 1 LLM             │──────────> User
                    │  Makes ALL decisions         │
                    │                             │
                    │  Tools (no brain):           │
                    │  ├── web_search_preview      │
                    │  ├── find_hotels()           │
                    │  ├── check_room_avail()      │
                    │  └── make_booking()          │
                    └─────────────────────────────┘
```

### What This Means
- **1 Agent**: Ayu — has GPT-4.1, system instructions, personality, makes autonomous decisions
- **4 Tools**: Python functions + Bing API — execute what Ayu tells them, no reasoning
- **Pattern**: Orchestrator Agent / Tool-Augmented Agent (ReAct)

### Why This Pattern
- Response times: 20-60s (web search) or 5-15s (hotel/booking only)
- Tools (`find_hotels`, `make_booking`) perform deterministic tasks that don't need LLM reasoning
- Production-recommended for most applications
- Simple to maintain and debug
- Split-layout frontend with live animated flow diagram showing exactly which tools are active

---

## 3. What is an Agent vs a Tool?

### Agent
An agent has its own **LLM brain** that can reason, decide, and act autonomously.

| Property | Agent |
|---|---|
| Has its own LLM | Yes (e.g., GPT-4.1, GPT-5) |
| Has instructions/personality | Yes (system prompt) |
| Makes decisions | Yes — decides WHAT to do, WHEN, and HOW |
| Can use tools | Yes |
| Can reason about results | Yes |
| Can refuse or ask back | Yes |
| Example | Ayu — decides to search web, then find hotels, then book |

### Tool
A tool is a **function** that an agent calls. It has no intelligence — it just executes.

| Property | Tool |
|---|---|
| Has its own LLM | No |
| Has instructions | No |
| Makes decisions | No — does exactly what it's told |
| Can reason | No |
| Can refuse | No |
| Example | `find_hotels("Jakarta", 150, "pool")` — filters data, returns results |

### In This System

| Component | Type | Has LLM? | Reasons? | Decides? |
|---|---|---|---|---|
| **Ayu** | Agent | Yes (GPT-4.1) | Yes | Yes |
| `web_search_preview` | Tool (Bing API) | No | No | No |
| `find_hotels()` | Tool (Python function) | No | No | No |
| `check_room_availability()` | Tool (Python function) | No | No | No |
| `make_booking()` | Tool (Python function) | No | No | No |

---

## 4. Three Agentic Patterns Explained

### Pattern 1: Agentic (Single Agent + Tools) — CURRENT IMPLEMENTATION

```
                    ┌─────────────────────────────┐
                    │      Ayu (GPT-5)            │
   User ──────────>│  1 Brain, 1 LLM             │──────────> User
                    │  Makes ALL decisions         │
                    │                             │
                    │  Tools (no brain):           │
                    │  ├── web_search (Bing)       │
                    │  ├── find_hotels() (Python)  │
                    │  ├── check_avail() (Python)  │
                    │  └── book_hotel() (Python)   │
                    └─────────────────────────────┘

Agents: 1 (Ayu)
Tools: 4 (Python functions + Bing API)
LLM calls per turn: 1
Speed: Fast (15-40s)
```

**How it works**: One brain decides everything. Tools are dumb executors — like hands
that do what the brain says. `find_hotels()` is a Python filter, `book_hotel()` is a
database insert. No intelligence in the tools.

**Analogy**: A solo travel agent with a phone book, a calendar, and a booking system
on her desk. She does all the thinking herself.

---

### Pattern 2: Multi-Agent (Multiple Agents, Each with Own LLM)

```
   User
    |
    v
┌──────────────────┐
│  Ayu (GPT-5)     │  Agent 1: Router/Orchestrator
│  Decides WHO      │  "User wants music events -> send to EventAgent"
│  to send to       │  "User wants hotels -> send to HotelAgent"
└────┬─────┬───────┘
     |     |
     v     v
┌─────────────┐  ┌──────────────┐  ┌──────────────┐
│ EventAgent  │  │ HotelAgent   │  │ BookingAgent │
│ (GPT-5)     │  │ (GPT-4.1)    │  │ (GPT-4.1)    │
│             │  │              │  │              │
│ Has own LLM │  │ Has own LLM  │  │ Has own LLM  │
│ Own instruct│  │ Own instruct  │  │ Own instruct │
│ Reasons     │  │ Reasons       │  │ Reasons      │
│ Uses Bing   │  │ Uses AI Search│  │ Uses Book API│
│ tool        │  │ tool          │  │ tool         │
└─────────────┘  └──────────────┘  └──────────────┘

Agents: 4 (each has its own GPT brain)
LLM calls per turn: 2 (Ayu + 1 sub-agent)
Speed: Medium (20-60s)
```

**How it works**: Multiple brains, each specialized. Ayu decides WHO to ask, then the
sub-agent receives the query, reasons about it with its own LLM, and returns an
intelligent response. The HotelAgent doesn't just filter data — it interprets the query,
decides what to search, and curates results.

**Key difference from Pattern 1**: `find_hotels` is no longer a dumb Python function —
it's a GPT-4.1 agent that THINKS about what hotels match and WHY.

**Analogy**: A senior travel agent (Ayu) who delegates to specialist colleagues —
an events expert, a hotel specialist, and a reservations manager. Each colleague
thinks independently.

---

### Pattern 3: A2A (Agent-to-Agent Protocol)

```
   User
    |
    v
┌──────────────┐     ┌──────────────┐
│  Ayu         │<--->│ EventAgent   │
│  (GPT-5)     │     │ (GPT-5)      │
│              │     │ Independent  │
│  Can talk to │     │ Can refuse   │
│  any agent   │     │ Can ask back │
│              │     └──────────────┘
│              │
│              │     ┌──────────────┐
│              │<--->│ HotelAgent   │
│              │     │ (GPT-4.1)    │
│              │     │ Independent  │
└──────────────┘     │ Can call     │
                     │ BookingAgent │
                     │ directly     │
                     └──────┬───────┘
                            |
                            v
                     ┌──────────────┐
                     │ BookingAgent │
                     │ (GPT-4.1)    │
                     │ Independent  │
                     │ Can reject   │
                     │ Can negotiate│
                     └──────────────┘

Agents: 4 (each independent, each has own LLM)
Communication: Agents talk to EACH OTHER (not just to Ayu)
LLM calls per turn: 2-5 (agents negotiate)
Speed: Slow (40-120s)
```

**How it works**: Agents are independent services that can communicate with EACH OTHER
via a protocol (like HTTP/JSON). HotelAgent can directly ask BookingAgent to check
availability without going through Ayu. Agents can refuse requests, ask clarifying
questions back, or delegate to other agents on their own.

**Key difference from Pattern 2**: In Multi-Agent, Ayu controls everything (hub-and-spoke).
In A2A, agents form a mesh — HotelAgent can talk to BookingAgent directly.

**Analogy**: Independent travel agencies in a network. The hotel agency can call the
booking agency directly. They negotiate, share info, and respond back to the customer.

---

## 5. Pattern Comparison Using This Use Case

### Side-by-Side

| | Agentic (Pattern 1) | Multi-Agent (Pattern 2) | A2A (Pattern 3) |
|---|---|---|---|
| **Agents** | 1 | 3-5 | 3-5 |
| **LLMs** | 1 (GPT-5) | 3-5 (GPT-5 + GPT-4.1) | 3-5 |
| **Tools** | Python functions (no brain) | Each agent has own tools | Each agent has own tools |
| **Who decides** | Ayu only | Ayu decides who to call | Agents decide independently |
| **Communication** | Agent to Tool (one-way) | Orchestrator to Agent (hub-spoke) | Agent to Agent (mesh) |
| **Agents talk to each other?** | No | No (only through Ayu) | **Yes** |
| **Speed** | Fast (15-40s) | Medium (20-60s) | Slow (40-120s) |
| **Complexity** | Simple | Medium | Complex |
| **Best for** | Production apps | Demo / specialized tasks | Enterprise systems |
| **Framework** | `AzureAIClient.as_agent()` + tools | `WorkflowBuilder` + multiple `as_agent()` | A2A protocol |

### Same Query in Each Pattern

**User says: "carikan hotel di Jakarta buat Hammersonic"**

**Pattern 1 (Agentic — current):**
```
Ayu thinks -> calls find_hotels("Jakarta",...) -> Python filters data -> Ayu presents
1 LLM call, 1 function execution
```

**Pattern 2 (Multi-Agent):**
```
Ayu thinks "need hotels" -> sends to HotelAgent (GPT-4.1)
HotelAgent thinks -> "Hammersonic is at PIK2, I should find hotels near Ancol/PIK"
  -> queries AI Search -> reasons about proximity
  -> "Azure Bay Resort is closest because Ancol is near PIK2"
  -> returns curated response to Ayu
Ayu presents to user
2 LLM calls, richer reasoning
```

**Pattern 3 (A2A):**
```
Ayu sends to HotelAgent
HotelAgent thinks -> asks EventAgent "where is Hammersonic exactly?"
EventAgent checks -> "NICE PIK2, coordinates X,Y"
HotelAgent uses location -> queries hotels -> sorts by distance
HotelAgent asks BookingAgent "check availability for top 3"
BookingAgent checks -> "Hotel A full, Hotel B available, Hotel C available"
HotelAgent returns curated + available-only list to Ayu
3-4 LLM calls, agents collaborate autonomously
```

---

## 6. Component Details

### Ayu — The Agent (GPT-4.1)
- **Type**: Orchestrator Agent
- **Model**: GPT-4.1 (Azure AI Foundry deployment: `gpt-41`, 200K TPM, 200 RPM)
- **Capabilities**: Reasoning, decision-making, conversation memory, tool calling, web search
- **Instructions**: ~1200 chars defining personality, rules, conversation flow, hotel DB areas
- **Tools**: `web_search_preview`, `find_hotels()`, `check_room_availability()`, `make_booking()`

### web_search_preview — Tool (Bing API)
- **Type**: Built-in Foundry tool
- **Purpose**: Search public web for events, weather, festivals, news
- **No LLM**: Just calls Bing API and returns results
- **Used when**: User asks about events, activities, "what's happening"

### find_hotels() — Tool (Python Function)
- **Type**: Custom function tool
- **Purpose**: Filter hotel database (52 documents from Azure AI Search)
- **No LLM**: Deterministic Python filtering (city match, price check, amenity check)
- **Data**: 12 hotels across Jakarta(5), Bali(2), Singapore(2), KL(1), Bangkok(2)
- **Used when**: User asks about hotels, accommodation, where to stay

### check_room_availability() — Tool (Python Function)
- **Type**: Custom function tool
- **Purpose**: Check room inventory for specific dates
- **No LLM**: Checks in-memory booking store against inventory
- **Used when**: Before booking, to confirm rooms are available

### make_booking() — Tool (Python Function)
- **Type**: Custom function tool
- **Purpose**: Create hotel reservation
- **No LLM**: Generates booking ID, stores in memory, returns confirmation
- **Used when**: User confirms they want to book

### Hotel Data (Azure AI Search)
- **Source**: Azure AI Search index `hotel-data-index` on `foundryiqdemo.search.windows.net`
- **Documents**: 52 total (12 hotels + 28 pricing + 12 policies)
- **Cities**: Jakarta, Bali, Singapore, Kuala Lumpur, Bangkok
- **Price range**: $45/night (Thamrin City Inn) to $680/night (Bali beachfront villa)

---

## 7. Conversation Flow Example

### The Hammersonic Booking Flow (Full Working Demo)

```
Turn 1: "saya ke jakarta bulan depan ada acara menarik?"
  |
  v
  Ayu (GPT-5) REASONS:
  "User wants: Jakarta + next month + interesting activities"
  "I should search the web for Jakarta events May 2026"
  |
  v  Ayu uses web_search_preview [TOOL - Bing, no LLM]
  |  Bing returns: Hammersonic, Java Jazz, Disney On Ice
  |
  v  Ayu REASONS about results, formats them conversationally
  └> Response: "Here are 3 events..." + offers to find hotels
```

```
Turn 2: "acara hammersonic menarik, carikan hotel"
  |
  v
  Ayu (GPT-5) REASONS:
  "User chose Hammersonic (May 2-3, PIK2)"
  "They want hotels -> I should call find_hotels"
  |
  v  Ayu calls find_hotels("Jakarta", 0, "any", "any") [TOOL - Python filter, no LLM]
  |  Returns: 4 hotels with prices from database
  |
  v  Ayu REASONS: filters for proximity to PIK2, ranks options
  └> Response: "Here are 4 options near PIK2..." + offers to book
```

```
Turn 3: "azure bay resort, standard saja"
  |
  v
  Ayu (GPT-5) REASONS:
  "User chose Azure Bay Resort, standard room"
  "Dates = Hammersonic = May 2-4 (remembered from conversation)"
  "I need guest name before booking"
  |
  v  Ayu calls check_room_availability("HTL-004", "standard", "2026-05-02", "2026-05-04")
  |  [TOOL - Python, no LLM]
  |  Returns: available, $120/night, $240 total
  |
  v  Ayu REASONS: room available, but need guest name
  └> Response: "Available! $240 total. What's your name?"
```

```
Turn 4: "sandy budiman, booking ya"
  |
  v
  Ayu (GPT-5) REASONS:
  "Guest = Sandy Budiman, all info complete -> BOOK NOW"
  |
  v  Ayu calls make_booking("HTL-004", "standard", "2026-05-02", "2026-05-04", "Sandy Budiman")
  |  [TOOL - Python, no LLM]
  |  Returns: BK-ACCAA7B5, confirmed, $240
  |
  v  Ayu REASONS: formats confirmation nicely
  └> Response: "Booking confirmed! BK-ACCAA7B5"
```

---

## 8. Technology Stack

| Layer | Technology |
|---|---|
| **Agent Framework** | Microsoft Agent Framework (`agent-framework-azure-ai==1.0.0rc3`) |
| **Agent Server** | Azure AI Agent Server (`azure-ai-agentserver-agentframework==1.0.0b16`) |
| **LLM Models** | GPT-4.1 (Ayu agent, 200K TPM), GPT-5 (available, 200K TPM) |
| **Web Search** | Bing via `web_search_preview` (built-in Foundry tool) |
| **Hotel Data** | Azure AI Search (`foundryiqdemo.search.windows.net/hotel-data-index`) |
| **Booking API** | In-memory Python (`booking_api.py`) |
| **Authentication** | Managed Identity — `ManagedIdentityCredential` in Azure, `DefaultAzureCredential` locally |
| **Frontend** | Split-layout HTML/JS: chat LEFT, animated SVG diagram + activity log RIGHT + collapsible "How It Works" info panel |
| **Agent Server** | Port 8080 in Azure (Container Apps), port 8088 locally (configurable via `PORT` env) |
| **Events Server** | Port 8091 (Python `http.server.HTTPServer` on separate daemon thread) |
| **Session Storage** | `FoundryConversationSessionRepository` (UUID-based conversation IDs) |
| **Region** | Southeast Asia |
| **Subscription** | `5a7c13bd-9a15-4380-ba67-4d972838bc0b` |
| **Resource Group** | `rg_aisearchgrounding_demo` |

### Azure Resources Created

| Resource | Type | Purpose |
|---|---|---|
| `hotelbooking-foundry` | AI Services (Foundry account) | Hosts LLM models |
| `hotelbooking-project` | AI Foundry Project | Project context for agents |
| `foundryiqdemo` | Azure AI Search | Hotel data index |
| `gpt-41` | Model Deployment (GlobalStandard, 200K TPM) | GPT-4.1 for Ayu agent + web search |
| `gpt-5` | Model Deployment (GlobalStandard, 200K TPM) | GPT-5 available for reasoning tasks |
| `ayu-travel-agent` | Azure Container App | Hosts the deployed application |
| `ayu-travel-agent-env` | Container Apps Environment | Managed environment for the container |
| `ca771814b914acr` | Azure Container Registry | Stores Docker images |
| `workspace-rgaisearchgroundingdemo*` | Log Analytics Workspace | Container app logging |

---

## 9. Deployment — Azure Container Apps

The application is deployed to **Azure Container Apps** with System Managed Identity.

### Deployed URL
`https://ayu-travel-agent.mangobeach-922aadcb.southeastasia.azurecontainerapps.io/`

### Architecture in Azure
```
Internet → Azure Container Apps (port 8080)
              ├── Agent Server (Starlette/Uvicorn)
              │     ├── POST /responses → Ayu agent
              │     └── GET / → frontend HTML
              └── Events Server (port 8091, internal only)
                    └── GET /events → real-time tool activity
```

### Authentication
```python
# Auto-detects Azure vs local:
if os.getenv("IDENTITY_ENDPOINT") or os.getenv("MSI_ENDPOINT"):
    credential = ManagedIdentityCredential()   # Azure Container Apps
else:
    credential = DefaultAzureCredential()      # Local dev (az cli)
```

### RBAC Roles Required
The Container App's System Managed Identity needs:

| Role | Scope | Why |
|------|-------|-----|
| `Cognitive Services Contributor` | Resource Group | Full data plane access including `agents/write` |
| `Cognitive Services OpenAI User` | Foundry Account | Model inference access |
| `Azure AI Developer` | Foundry Account | Project-level operations |

### Dockerfile
```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY setup_combined_index.py ./
EXPOSE 8080 8091
ENV PORT=8080
CMD ["python", "backend/main.py"]
```

### Deploy / Update
```powershell
cd c:\labs\tech\groundingsearch
az containerapp up --name ayu-travel-agent --resource-group rg_aisearchgrounding_demo --source . --ingress external --target-port 8080
```

---

## 10. FAQ

### Is this multi-agent?
**No.** There is 1 agent (Ayu) + 4 tools. Multi-agent requires multiple independent
LLM instances each with their own reasoning.

### Is this agentic?
**Yes.** Ayu autonomously decides what to do: when to search, when to find hotels,
when to book. She chains actions across turns and remembers context. This qualifies
as the "Tool-Augmented Agent" or "ReAct" agentic pattern.

### Is this A2A?
**No.** A2A (Agent-to-Agent) requires independent agents communicating with each other.
In this system, only Ayu makes decisions. The tools don't talk to each other.

### Why not use multi-agent or A2A?
- Multi-agent / A2A adds latency (40-120s vs 15-40s per turn)
- The tasks (filtering hotels, creating bookings) are deterministic — they don't need
  LLM reasoning
- A2A is better suited for complex enterprise scenarios where each agent manages a
  separate domain with nuanced decision-making
- The Orchestrator pattern is the production-recommended choice for this use case

### Could I convert this to multi-agent?
Yes. Replace each Python function tool with a separate `AzureAIClient.as_agent()`
instance. For example, `find_hotels()` would become a GPT-4.1 agent that receives
the search criteria, reasons about what hotels fit best, queries AI Search, and
returns curated recommendations (instead of just filtering). The earlier version of
this project used a 5-agent `WorkflowBuilder` pipeline (sequential pattern), but it
was 3-7x slower.

### Why is GPT-4.1 used instead of GPT-5 for Ayu?
GPT-4.1 is faster and has higher throughput (200 RPM vs 2000 RPM at same capacity).
It also supports `web_search_preview` (built-in Bing search). GPT-5 was used initially
but caused 429 rate limits due to lower RPM at the same TPM capacity. GPT-4.1 provides
a good balance of speed, capability, and quota for the orchestrator role.

### How does the real-time flow diagram work?
The frontend has a split layout: chat on the LEFT, animated SVG diagram + activity log
on the RIGHT. Two servers run simultaneously:
- **Port 8088**: Agent server (Uvicorn) — handles `/responses` and serves the frontend
- **Port 8091**: Events server (`http.server.HTTPServer` on a daemon thread) — serves
  `/events` for real-time tool activity. This server runs on a separate thread so it
  responds even when the agent server’s event loop is blocked by LLM calls.

Function tools (`find_hotels`, `check_room_availability`, `make_booking`) emit real-time
events via `emit()`. The frontend polls port 8091 every 400ms and animates the diagram:
tool nodes glow blue when active, turn green when done.

`web_search_preview` is a model-native tool (runs inside GPT, no server callback).
The frontend uses keyword detection to speculatively glow the Web Search node during
the LLM call, then confirms or cancels based on the response.

### How does conversation memory work?
The frontend sends `conversation: { id: "<UUID>" }` with `store: true` and
`previous_response_id` in each request. The server's `FoundryConversationSessionRepository`
uses the conversation ID as an internal session key to maintain state across turns.
Ayu receives the full message history on each turn, so she remembers "Jakarta",
"Hammersonic", and previously discussed dates across the entire session.

Note: The Foundry Conversations API may log warnings about the conversation ID format,
but the internal session mechanism works correctly regardless.

### What is the Bing grounding?
`web_search_preview` is a built-in Foundry tool that calls the Bing web search API.
When Ayu decides she needs real-time web information (events, weather, promotions),
she invokes this tool. Bing returns search results, and Ayu interprets and presents
them. The Bing search is a **tool** (no LLM), not an agent — it cannot reason or
make decisions.

### What is the AI Search grounding?
The hotel data (52 documents: hotels, pricing, policies) is indexed in Azure AI Search
at `foundryiqdemo.search.windows.net`. In the current architecture, this data is loaded
at startup and embedded in the `find_hotels()` Python function as a filtered dataset. In
an earlier version, the Knowledge Agent (GPT-4.1) queried AI Search directly using the
`azure_ai_search` Foundry tool via `FoundryToolsContextProvider`.

### What went wrong with the 5-agent pipeline?
The earlier architecture used `WorkflowBuilder` with 5 sequential agents:
TravelPlanner -> WebGrounding -> HotelFinder -> TravelAdvisor -> BookingAgent.
Issues encountered:
1. **Speed**: 60-110 seconds per message (every message ran ALL 5 agents)
2. **All-or-nothing**: Simple "Hi" triggered the entire pipeline
3. **FoundryToolsContextProvider incompatibility**: AI Search tools caused `invalid_payload` errors in workflow mode
4. **Concurrent execution errors**: `"Workflow is already running"` on second request (fixed with factory pattern)
5. **Chat showed internal data**: `INTENT:`, `WEB_CONTEXT:` leaked into chat bubbles

The current Orchestrator pattern solved all of these by using 1 agent with on-demand tool dispatch.
