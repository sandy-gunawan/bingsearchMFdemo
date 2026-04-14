# Ayu — Travel AI Assistant with Bing Search Grounding

A travel chatbot built with **Microsoft Agent Framework** and **Azure AI Foundry** that autonomously searches the web for events, finds hotels from a grounded database, and books rooms — all through a single AI agent (GPT-4.1) with 4 tools.

## Live Demo

**https://ayu-travel-agent.mangobeach-922aadcb.southeastasia.azurecontainerapps.io/**

## Architecture

**Orchestrator Pattern** — 1 Agent + 4 Tools

```
                    ┌─────────────────────────────┐
                    │      Ayu (GPT-4.1)          │
   User ──────────>│  1 Brain, 1 LLM             │──────────> User
                    │  Autonomously decides        │
                    │                             │
                    │  Tools (no brain):           │
                    │  ├── web_search_preview      │  ← Bing web search (model-native)
                    │  ├── find_hotels()           │  ← 52-doc hotel database
                    │  ├── check_room_avail()      │  ← Booking inventory
                    │  └── make_booking()          │  ← Reservation system
                    └─────────────────────────────┘
```

- **Ayu** (GPT-4.1) is the single AI agent that autonomously decides which tool to call
- **No hardcoded routing** — the LLM reads the user's message and picks the right tool
- **web_search_preview** is a model-native Bing search tool built into Azure AI Foundry
- **find_hotels**, **check_room_availability**, **make_booking** are Python function tools

## Features

- 🌐 **Bing Web Search Grounding** — Real-time event/news search via `web_search_preview`
- 🏨 **Hotel Database** — 52 documents (12 hotels, 28 pricing, 12 policies) from Azure AI Search
- 📋 **Room Availability** — Check inventory before booking
- ✅ **Booking System** — In-memory reservation with confirmation IDs
- 🔒 **Managed Identity** — No API keys, uses `ManagedIdentityCredential` in Azure
- 📊 **Live Flow Diagram** — Animated SVG showing which tools are active in real-time
- 📝 **Activity Log** — Timestamped debug log of every tool call
- ℹ️ **How It Works Panel** — Collapsible architecture explanation for demos

## Screenshot

The UI has a split layout:
- **LEFT**: Chat with Ayu
- **RIGHT TOP**: Animated flow diagram (User → Ayu → Tools → Data Sources)
- **RIGHT MIDDLE**: Collapsible "How It Works" architecture explanation
- **RIGHT BOTTOM**: Activity log with real-time timestamps

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Framework | `agent-framework-azure-ai` 1.0.0rc3 |
| Agent Server | `azure-ai-agentserver-agentframework` 1.0.0b16 |
| LLM | GPT-4.1 (200K TPM) via Azure AI Foundry |
| Web Search | Bing via `web_search_preview` (model-native) |
| Hotel Data | Azure AI Search (52 docs) |
| Auth | Managed Identity (`ManagedIdentityCredential`) |
| Hosting | Azure Container Apps (Southeast Asia) |
| Frontend | Vanilla HTML/JS/CSS (single file) |
| Python | 3.13 |

## Run Locally

```bash
# Prerequisites: Python 3.13+, az login, AI Foundry resources

cd groundingsearch
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r backend/requirements.txt

# Set env vars (or create backend/.env)
export FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
export FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-41

python backend/main.py
# Agent server: http://localhost:8088
# Events server: http://localhost:8091 (real-time tool activity)
```

## Deploy to Azure Container Apps

```bash
az containerapp up \
  --name ayu-travel-agent \
  --resource-group rg_aisearchgrounding_demo \
  --location southeastasia \
  --source . \
  --ingress external \
  --target-port 8080

# Enable Managed Identity
az containerapp identity assign --name ayu-travel-agent --resource-group rg_aisearchgrounding_demo --system-assigned

# Assign RBAC (replace $principalId)
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role "Cognitive Services Contributor" --scope "/subscriptions/<sub-id>/resourceGroups/rg_aisearchgrounding_demo"
```

## Project Structure

```
groundingsearch/
├── backend/
│   ├── main.py              # Ayu agent (GPT-4.1) + 4 tools + dual servers
│   ├── booking_api.py       # In-memory booking API (12 hotels)
│   ├── travel_policy.py     # Company travel policy data
│   └── requirements.txt     # Python dependencies
├── frontend/
│   └── index.html           # Split layout: chat + diagram + info panel + log
├── docs/
│   ├── ARCHITECTURE.md      # Detailed architecture & patterns documentation
│   ├── AGENTIC_PATTERNS.md  # Agentic concepts guide
│   └── HOWTO.md             # How to run & deploy
├── Dockerfile               # Container image (Python 3.13-slim)
├── .dockerignore
├── setup_combined_index.py  # Create/populate AI Search index
└── README.md                # This file
```

## Example Conversation

```
You: I'm going to Jakarta next month, any music events?
Ayu: 🎵 Hammersonic Festival — 📍 NICE PIK2 — 📅 May 2-3
     🎵 Java Jazz Festival — 📍 NICE PIK2 — 📅 May 29-31
     Want me to find hotels nearby?

You: Yes, find hotels
Ayu: 🏨 Senayan Grand Hotel (5★) — $185/night — near GBK
     🏨 SCBD Business Hotel (4★) — $95/night — near MRT
     Shall I book one?

You: Book SCBD, standard room, Budi Gunawan
Ayu: ✅ Booking confirmed! BK-A1B2C3D4
     SCBD Business Hotel, Standard, May 29-31
     Guest: Budi Gunawan, Total: $190
```

## Related Projects

- **Corporate Travel Multi-Agent Demo** (`../corporate-travel/`) — Pattern 2: 5 real LLM agents (PolicyAgent, BudgetAgent, ItineraryAgent, RiskAgent + BookingTool)
- See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed comparison of Orchestrator vs Multi-Agent patterns

## License

Demo/educational project — Microsoft Agent Framework + Azure AI Foundry

---

*Built with Microsoft Agent Framework (`agent-framework-azure-ai`) + Azure AI Foundry + Managed Identity*
