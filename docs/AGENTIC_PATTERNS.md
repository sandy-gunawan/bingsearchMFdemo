# Agentic Patterns — Concepts & Definitions

This document explains the core concepts of agentic AI architectures
using the Hotel Booking use case as a concrete example.

---

## Core Concepts

### What is an "Agent"?

An agent is an AI system that has:
1. **Its own LLM** (e.g., GPT-5, GPT-4.1) — the "brain"
2. **Instructions** — what it should do and how to behave
3. **Autonomous decision-making** — it decides WHAT to do without being told each step
4. **Tools** — capabilities it can invoke (search, APIs, functions)
5. **Memory** — remembers context across interactions

An agent is NOT just a chatbot. A chatbot responds to prompts. An agent
takes ACTIONS — it decides when to search, when to call an API, when to
ask for more info, and when to present results.

### What is a "Tool"?

A tool is a function that an agent can call. It has:
1. **No LLM** — no brain, no reasoning
2. **No instructions** — no personality or goals
3. **No decisions** — does exactly what it's told
4. **Input/Output** — receives parameters, returns data

Tools are the "hands" of an agent. The agent (brain) decides
when and how to use them.

**Examples of tools:**
- `web_search("Jakarta music events May 2026")` — calls Bing API, returns results
- `find_hotels("Jakarta", 150, "pool")` — queries a database, returns matching hotels
- `book_hotel("HTL-004", "standard", "2026-05-02", "John")` — inserts a record

### What Makes Something "Agentic"?

A system is agentic when it exhibits these traits:

| Trait | Description | Example |
|---|---|---|
| **Autonomy** | Makes decisions without explicit instructions | Decides to search web when user mentions a city |
| **Goal-oriented** | Works toward a user's objective | Helps user go from "I want to travel" to "booking confirmed" |
| **Tool use** | Invokes external capabilities | Calls Bing search, queries hotel database |
| **Multi-step reasoning** | Chains multiple actions | Search events -> find hotels near venue -> book |
| **Proactive** | Suggests next steps | "Want me to find hotels nearby?" after showing events |
| **Adaptive** | Changes behavior based on context | Different response for "hi" vs "book this hotel" |

---

## Three Architectural Patterns

### Pattern 1: Agentic / Orchestrator (Single Agent + Tools)

```
   User <---> [Agent + Tools]

   - 1 agent with LLM
   - Multiple tools (functions without LLM)
   - Agent decides which tools to call
   - Fast, simple, production-ready
```

**When to use:**
- Tools perform deterministic tasks (filtering, CRUD, API calls)
- You need fast response times
- One "brain" is sufficient for all decisions

**Microsoft Framework implementation:**
```python
agent = AzureAIClient(...).as_agent(
    name="Ayu",
    tools=[find_hotels, make_booking]
)
```

---

### Pattern 2: Multi-Agent / Orchestrator with Sub-Agents

```
   User <---> [Orchestrator Agent]
                    |
              ┌─────┼─────┐
              v     v     v
          [Agent] [Agent] [Agent]
          
   - 1 orchestrator agent decides WHO to call
   - Multiple sub-agents, each with OWN LLM
   - Sub-agents reason independently
   - Hub-and-spoke communication
```

**When to use:**
- Sub-tasks require independent reasoning
- Different expertise needed (events specialist vs hotel specialist)
- You want richer, more nuanced responses

**Microsoft Framework implementation:**
```python
# Each sub-agent has its own LLM
event_agent = AzureAIClient(model="gpt-5").as_agent(name="EventAgent", ...)
hotel_agent = AzureAIClient(model="gpt-41").as_agent(name="HotelAgent", ...)

# Orchestrator routes to sub-agents
workflow = WorkflowBuilder(start_executor=event_agent)
    .add_edge(event_agent, hotel_agent)
    .build()
```

**Key difference from Pattern 1:**
In Pattern 1, `find_hotels()` is a Python function that filters data.
In Pattern 2, `HotelAgent` is a GPT-4.1 that REASONS about which hotels
fit best and explains WHY.

---

### Pattern 3: A2A (Agent-to-Agent Protocol)

```
   User <---> [Agent A]
                 ^  |
                 |  v
              [Agent B] <---> [Agent C]
              
   - Multiple independent agents
   - Agents talk to EACH OTHER (mesh network)
   - Each agent can initiate communication
   - Agents can refuse, negotiate, delegate
```

**When to use:**
- Agents are independently deployed services
- Agents need to negotiate or collaborate
- Complex enterprise scenarios with separate teams owning each agent
- Cross-organization integration

**Key difference from Pattern 2:**
In Pattern 2, only the orchestrator talks to sub-agents (hub-spoke).
In Pattern 3, any agent can talk to any other agent (mesh). HotelAgent
can ask BookingAgent directly without going through the orchestrator.

---

## Pattern Comparison Table

| Aspect | Agentic (P1) | Multi-Agent (P2) | A2A (P3) |
|---|---|---|---|
| Agents | 1 | 3-5 | 3-5 |
| LLM calls/turn | 1 | 2 | 2-5 |
| Speed | Fast (15-40s) | Medium (20-60s) | Slow (40-120s) |
| Complexity | Low | Medium | High |
| Communication | Agent->Tool | Orchestrator->Agent | Agent<->Agent |
| Agent independence | N/A | Low (controlled by orchestrator) | High (autonomous) |
| Best for | Production apps | Specialized reasoning | Enterprise/cross-org |
| Microsoft Framework | `as_agent()` + tools | `WorkflowBuilder` | A2A protocol |

---

## Choosing the Right Pattern

```
Do your tasks need LLM reasoning?
├── No  --> Pattern 1 (Agentic + Tools)
│         Fast, simple, production-ready
│
├── Yes, but one coordinator is enough?
│   └── Pattern 2 (Multi-Agent)
│       Orchestrator routes to specialized agents
│
└── Yes, and agents need to collaborate independently?
    └── Pattern 3 (A2A)
        Mesh communication, agent autonomy
```

For the Hotel Booking use case:
- **Filtering hotels by price/city** = deterministic = Tool (no LLM needed)
- **Creating a booking record** = deterministic = Tool (no LLM needed)
- **Searching the web for events** = API call = Tool (no LLM needed)
- **Deciding WHEN to search, WHAT to recommend, HOW to present** = reasoning = Agent (LLM needed)

Therefore: **Pattern 1 (Agentic)** is the right choice. One brain (Ayu/GPT-5) handles
all the reasoning. The deterministic tasks are tools.
