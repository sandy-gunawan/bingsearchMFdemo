# How to Run the Hotel Booking AI

## Prerequisites
- Python 3.13+ installed
- Azure CLI logged in (`az login`)
- Active Azure subscription with AI Foundry resources
- Docker (for container deployment only)

## Quick Start

### 1. Activate virtual environment
```powershell
cd c:\labs\tech\groundingsearch
.\.venv\Scripts\Activate.ps1
```

### 2. Start the server
```powershell
.\.venv\Scripts\python.exe backend\main.py
```

This starts two servers:
- **Port 8088** — Agent server (chat API + frontend)
- **Port 8091** — Events server (real-time tool activity for diagram)

### 3. Open the chat
Navigate to: **http://localhost:8088**

You'll see a split layout:
- **LEFT**: Chat with Ayu
- **RIGHT TOP**: Animated flow diagram (User → Ayu → Tools)
- **RIGHT BOTTOM**: Activity log with real-time timestamps

## Project Structure

```
groundingsearch/
├── backend/
│   ├── main.py              # Ayu agent (GPT-4.1) + tools + dual servers
│   ├── booking_api.py       # In-memory booking API (12 hotels)
│   ├── travel_policy.py     # Company travel policy data
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Azure configuration (local dev only)
├── frontend/
│   └── index.html           # Split layout: chat + diagram + info panel + activity log
├── Dockerfile               # Container image definition (Python 3.13-slim)
├── .dockerignore             # Docker build exclusions
├── setup_combined_index.py  # Create/populate AI Search index (52 docs)
├── setup_indexes.py         # Original 3-index setup
├── test_api.py              # API test script
├── req.md                   # Original requirements document
├── docs/
│   ├── ARCHITECTURE.md      # Architecture & patterns documentation
│   ├── AGENTIC_PATTERNS.md  # Agentic concepts guide
│   └── HOWTO.md             # This file
└── .venv/                   # Python virtual environment (local dev)
```

## Environment Variables (.env)

```
FOUNDRY_PROJECT_ENDPOINT=https://hotelbookingfoundry.services.ai.azure.com/api/projects/hotelbooking-project
AZURE_AI_PROJECT_ENDPOINT=https://hotelbookingfoundry.services.ai.azure.com/api/projects/hotelbooking-project
FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-41
AI_SEARCH_CONNECTION_ID=/subscriptions/.../connections/aisearch-foundryiqdemo
AI_SEARCH_INDEX_NAME=hotel-data-index
```

## Recreate Hotel Data

To reload the 52 hotel documents into Azure AI Search:

```powershell
.\.venv\Scripts\python.exe setup_combined_index.py
```

This creates:
- 12 hotels (Jakarta 5, Bali 2, Singapore 2, KL 1, Bangkok 2)
- 28 pricing documents
- 12 policy documents

## Common Issues

### Port 8088 or 8091 already in use
```powershell
Get-NetTCPConnection -LocalPort 8088,8091 | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

### "No Application Insights connection found"
This is a non-critical warning. The server still works — it just can't export telemetry.

### Rate limiting (429 errors)
Model deployments are set to 200K TPM / 200 RPM (GPT-4.1) and 200K TPM / 2000 RPM (GPT-5).
If you hit 429s, wait 60 seconds for quota to reset. Check current capacity:
```powershell
az cognitiveservices account deployment show --name hotelbooking-foundry --resource-group rg_aisearchgrounding_demo --deployment-name gpt-41 --query "{capacity:sku.capacity,rateLimit:properties.rateLimits}" --output json
```

### Conversation ID warnings
The server logs `"Malformed identitifer"` warnings from the Foundry Conversations API.
These are non-critical — the internal session mechanism works correctly using the
conversation ID as a key. Conversation memory is maintained across turns.

## Sample Conversation

1. "I am going to Jakarta next month, any interesting events?"
2. "Hammersonic looks interesting, find hotels nearby"
3. "Azure Bay Resort, standard room please"
4. "Sandy Budiman, book it"

Expected: Booking confirmation with ID like `BK-XXXXXXXX`

## Deploy to Azure Container Apps

### Live URL
https://ayu-travel-agent.mangobeach-922aadcb.southeastasia.azurecontainerapps.io/

### First-time deployment
```powershell
cd c:\labs\tech\groundingsearch

az containerapp up `
  --name ayu-travel-agent `
  --resource-group rg_aisearchgrounding_demo `
  --location southeastasia `
  --source . `
  --ingress external `
  --target-port 8080 `
  --env-vars "FOUNDRY_PROJECT_ENDPOINT=https://hotelbookingfoundry.services.ai.azure.com/api/projects/hotelbooking-project" "AZURE_AI_PROJECT_ENDPOINT=https://hotelbookingfoundry.services.ai.azure.com/api/projects/hotelbooking-project" "FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-41" "PORT=8080"
```

### Enable Managed Identity + RBAC
```powershell
# Enable System Managed Identity
az containerapp identity assign --name ayu-travel-agent --resource-group rg_aisearchgrounding_demo --system-assigned

# Get the principal ID
$principalId = az containerapp identity show --name ayu-travel-agent --resource-group rg_aisearchgrounding_demo --query "principalId" -o tsv

# Assign required roles
az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role "Cognitive Services Contributor" --scope "/subscriptions/5a7c13bd-9a15-4380-ba67-4d972838bc0b/resourceGroups/rg_aisearchgrounding_demo"

az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role "Cognitive Services OpenAI User" --scope "/subscriptions/5a7c13bd-9a15-4380-ba67-4d972838bc0b/resourceGroups/rg_aisearchgrounding_demo/providers/Microsoft.CognitiveServices/accounts/hotelbooking-foundry"

az role assignment create --assignee-object-id $principalId --assignee-principal-type ServicePrincipal --role "Azure AI Developer" --scope "/subscriptions/5a7c13bd-9a15-4380-ba67-4d972838bc0b/resourceGroups/rg_aisearchgrounding_demo/providers/Microsoft.CognitiveServices/accounts/hotelbooking-foundry"
```

### Update after code changes
```powershell
az containerapp up --name ayu-travel-agent --resource-group rg_aisearchgrounding_demo --source . --ingress external --target-port 8080
```

### Check logs
```powershell
az containerapp logs show --name ayu-travel-agent --resource-group rg_aisearchgrounding_demo --type console --tail 30
```

### Key differences: local vs Azure
| | Local | Azure Container Apps |
|---|---|---|
| Agent port | 8088 (`PORT` env) | 8080 |
| Events port | 8091 (accessible) | 8091 (internal only) |
| Auth | `DefaultAzureCredential` (az cli) | `ManagedIdentityCredential` (system MI) |
| Events diagram | Real-time polling | Speculative glow only (port 8091 not exposed) |
