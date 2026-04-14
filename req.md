
requirement.md
1. Scenario Overview – Hotel Booking Chat Application
This document defines an end‑to‑end, production‑ready architecture for a Hotel Booking Chat Application using Azure AI Foundry (NEW Foundry) with a multi‑agent pattern.
The solution covers:

Frontend (Web / Mobile)
Backend (API & orchestration)
Enterprise RAG using Azure AI Search (Foundry IQ)
Public‑web grounding using Grounding with Bing Search
Multi‑agent reasoning using GPT‑4.1 and GPT‑5
The document is written as a build contract and can be passed directly to an AI builder agent or engineering team.


2. Why Use the New Azure AI Foundry
✅ Yes – this solution is best built using the NEW Azure AI Foundry, because it provides:

Native Agent Service (multi‑agent orchestration)
Foundry IQ for enterprise RAG (Azure AI Search, files)
Built‑in Bing grounding as a managed tool

Centralized governance, tracing, evaluation, and cost visibility
Future‑proof model routing (GPT‑4.1 today, GPT‑5 tomorrow)
This architecture aligns with Microsoft’s recommended agentic RAG + reasoning pattern.


3. Business Use Case
User Goals
Users interact with a chat interface to:

Search hotels (by city, date, price, amenities)
Ask policy questions (cancellation, refund, payment)
Compare hotels
Get recommendations
Complete or hand off a booking
Example User Questions

“Show me 4‑star hotels in Bali for next weekend under $200.”
“Does Hotel ABC allow free cancellation?”
“Compare Hotel A and Hotel B near the airport.”
“Is there any promotion today?”


4. High‑Level Architecture (End‑to‑End)
[ Frontend (Web / Mobile Chat UI) ]
            ↓
[ Backend API / Orchestrator ]
            ↓
[ Reasoning Agent – GPT‑5 ]
    ↓                 ↓
[ Knowledge Agent ]   [ Bing Grounding ]
[ GPT‑4.1 + AI Search ]
            ↓
[ Azure AI Search Indexes ]
            ↓
[ Hotel Data Sources ]




5. Frontend (FE) Requirements
Channels

Web (React / Next.js)
Mobile (Flutter / iOS / Android)
Responsibilities

Chat UI
Session / conversation ID
Streaming responses
Rich cards (hotel list, price, CTA buttons)
Example FE Payload
{
  "session_id": "abc-123",
  "user_input": "Find hotels in Jakarta this weekend with a pool",
  "context": {
    "language": "en",
    "currency": "USD"
  }
}




6. Backend / Orchestration Layer
Responsibilities

Authentication & rate limiting
Conversation state storage
Agent orchestration
Tool control and enforcement
Recommended Services

Azure App Service or Container Apps
Azure API Management
Azure Cosmos DB (chat state)
The backend never embeds business rules inside prompts. It routes requests to agents and validates their outputs.


7. Agent Design
7.1 Agent A – Knowledge Agent (Hotel Knowledge)
Purpose
Provide grounded, trusted hotel information from internal systems.
Model

GPT‑4.1 (mandatory)
Knowledge Sources (Foundry IQ)
Azure AI Search Indexes

hotels-index

Hotel name, star rating, location
Amenities (pool, wifi, breakfast)
Room types

pricing-availability-index

Nightly price
Date availability
Promotions

policy-index

Cancellation rules
Refund policy
Payment methods
Sample Hotel Document
{
  "hotel_id": "HTL-001",
  "name": "Azure Bay Resort",
  "city": "Jakarta",
  "stars": 4,
  "amenities": ["pool", "wifi", "gym"],
  "price_per_night": 150,
  "cancellation": "Free until 24h before check-in",
  "last_updated": "2026-03-20"
}


Output Contract (STRICT)
{
  "facts": [
    {
      "type": "hotel",
      "name": "Azure Bay Resort",
      "price": 150,
      "availability": true,
      "source": "hotels-index"
    }
  ],
  "citations": ["hotels-index"]
}


Agent A must not recommend, rank, or decide.


7.2 Agent B – Reasoning Agent (Conversation & Recommendation)
Purpose

Understand user intent
Request data from Agent A
Perform comparison & reasoning
Generate conversational responses
Model

GPT‑5 or GPT‑5‑chat
Capabilities

Multi‑step reasoning
Filtering logic (price, stars, amenities)
Recommendation explanation
Optional Tool

Grounding with Bing Search (public only)
Example Bing Use Cases

“Is there any public holiday promotion in Jakarta hotels today?”
“Is Hotel XYZ still open?”
Agent B never accesses Azure AI Search directly.


8. Inter‑Agent Workflow
Step‑by‑Step

User asks a question
Agent B interprets intent
Agent B sends structured query to Agent A
Agent A retrieves grounded data
Agent B reasons and formats the answer



Backend returns response to FE


9. Booking Flow (Optional Extension)
When user confirms booking intent:

Agent B hands off to backend
Backend calls Hotel Booking API (non‑AI)

AI does NOT execute transactions
This keeps AI stateless and safe.


10. Non‑Functional Requirements
Security

Managed Identity for all agents
Agent A has exclusive access to search indexes
Observability

Foundry Tracing
App Insights
Prompt + retrieval logs
Cost Control

Default queries handled by GPT‑4.1
GPT‑5 invoked only for reasoning & comparison


11. Why This Architecture Works
✅ Clear data ownership ✅ No hallucinated pricing or availability ✅ Scales across regions ✅ Ready for production ✅ Fully aligned with Azure AI Foundry best practices


12. Summary

✅ Use Azure AI Foundry (new)
✅ Use GPT‑4.1 for Hotel RAG
✅ Use GPT‑5 for reasoning & conversation
✅ Combine Foundry IQ + Bing grounding
This is the recommended enterprise pattern for a Hotel Booking Chat application.




13. Testing Strategy (Unit, Integration & End‑to‑End)
Testing is a first‑class requirement for this solution. The testing model follows Microsoft Foundry best practices for agentic systems, using clear separation of unit tests, integration tests, and end‑to‑end (E2E) scenarios.


13.1 Test Data Creation (Shared Across All Tests)
Test Data Sources
All tests MUST use deterministic, versioned test datasets to ensure repeatability.
Azure AI Search – Test Indexes
Create separate indexes for testing:

hotels-index-test
pricing-availability-index-test
policy-index-test
Sample Test Hotel Documents
{
  "hotel_id": "TEST-HTL-001",
  "name": "Test Azure Bay Resort",
  "city": "Jakarta",
  "stars": 4,
  "amenities": ["pool", "wifi"],
  "price_per_night": 120,
  "available_dates": ["2026-05-01", "2026-05-02"],
  "cancellation": "Free until 24h before check‑in",
  "last_updated": "2026-04-01"
}

Test data MUST:

Be clearly labelled (TEST‑ prefix)
Never mix with production data
Be resettable via CI/CD


13.2 Unit Tests
Scope
Validate individual components in isolation without calling external systems.
Components Covered
Frontend (FE)

Intent detection UI logic
Message formatting
Error states and retry UI
Backend

API request validation
Agent routing logic
Schema validation (Agent A output contract)
Agent A (GPT‑4.1 – Knowledge Agent)
Unit tests should verify:

Correct Azure AI Search query formulation
Enforcement of structured JSON output
No recommendations or rankings returned
Sample Unit Test Case – Agent A

Test Case	Input	Expected Output
Retrieve hotels with pool	"Hotels in Jakarta with pool"	JSON with hotels only from hotels-index-test



13.3 Integration Tests
Scope
Validate interaction between services, including agents and data sources.
Scenarios
Integration Test 1 – Agent A + Azure AI Search
Input:


"Show hotels in Jakarta with pool"


Expected:

Azure AI Search queried correctly
Results grounded in test index
Structured response conforms to contract


Integration Test 2 – Agent B + Agent A
Input:


"Recommend a 4‑star hotel in Jakarta"


Flow:

Agent B parses intent
Agent B requests data from Agent A
Agent A returns grounded facts
Agent B reasons with NO direct data access
Assertions:

Agent B never calls Azure AI Search
Final response references grounded facts only


Integration Test 3 – Agent B + Bing Grounding
Input:


"Is there any public holiday promotion in Jakarta hotels?"


Expected:

Bing grounding is triggered
Only public information is used
No enterprise data leakage


13.4 End‑to‑End (E2E) Tests
Scope
Validate the entire user journey from frontend to AI and back.


E2E Scenario 1 – Hotel Search
User Action (Frontend):


"Find hotels in Jakarta this weekend with a pool"


Expected Flow:

FE sends chat request
Backend orchestrates Agent B
Agent B queries Agent A
Agent A retrieves data
Agent B formats response
FE displays hotel cards
Assertions:

Hotels shown match test data
Prices are correct
No hallucinated amenities


E2E Scenario 2 – Hotel Comparison
User Action:


"Compare Test Azure Bay Resort and Test City Inn"


Expected:

Feature‑by‑feature comparison
Explanation grounded in Agent A facts


E2E Scenario 3 – Booking Handoff
User Action:


"Book Test Azure Bay Resort for May 1"


Expected:

AI identifies booking intent
Control handed to backend booking API
AI does NOT execute transaction


13.5 AI Quality & Safety Evaluation
In addition to functional tests, use Azure AI Foundry Evaluations for:

Groundedness
Relevance
Safety
Hallucination detection
Evaluations should be automated and run in CI/CD pipelines.


13.6 Test Automation & CI/CD
Recommended Automation

GitHub Actions / Azure DevOps Pipelines
Separate stages:Unit Tests
Integration Tests
E2E Tests
AI Evaluation
Environment Strategy

Environment	Purpose
DEV	Fast iteration
TEST	Automated testing
PROD	Live traffic



13.7 Summary – Testing Philosophy
✅ Test agents like distributed systems, not chatbots ✅ Validate data grounding explicitly ✅ Separate test data from production ✅ Automate evaluations continuously
