# Frontend API Contract
Base URL: `VITE_API_BASE_URL` (default `http://localhost:8000`). All routes use `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend status |
| POST | `/rfps/upload` | Multipart field `file` |
| GET | `/rfps` | List RFPs |
| GET | `/rfps/{id}` | RFP details |
| POST | `/rfps/{id}/analyze` | Analyze RFP |
| GET | `/proposals` | List proposals |
| POST | `/proposals/generate` | Generate proposal; payload currently `{rfp_id, company_name?, additional_context?}` |
| GET | `/proposals/{id}` | Proposal detail |
| POST | `/proposals/{id}/feedback` | Feedback integration method |
| GET | `/memory/insights` | Memory lessons |

The frontend accepts list arrays or `{items:[]}`, wrapped or direct RFP/proposal objects. Confirm exact field names with the backend team. Enable CORS for localhost:5173. Never expose Groq/Hindsight secrets in browser code. Missing RFP facts must remain unspecified.
