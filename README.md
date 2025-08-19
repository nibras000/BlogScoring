# LawVriksh GenAI Assignment — Submission

## Stack
- Backend: FastAPI + Uvicorn (Python)
- Frontend: Vite + React + TypeScript
- Postman: collection included under /postman

## Quickstart (local)

### Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate          
pip install -r requirements.txt

# Create .env from .env.example and fill:
# API_KEY=<random-string>
# OPENAI_API_KEY=sk-... (optional)
# MODEL_NAME=gpt-4o-mini
# ALLOWED_ORIGINS=["http://localhost:5173"]
# DISABLE_OPENAI=true  # keeps demo working without credits

python -m uvicorn src.app:app --reload --host 127.0.0.1 --port 8000 --env-file .env
# Open http://127.0.0.1:8000/docs


Frontend
cd frontend
npm install
# Create .env.local from .env.local.sample and fill:
# VITE_API_BASE_URL=http://127.0.0.1:8000
# VITE_API_KEY=<same as backend API_KEY>

npm run dev
# Open http://localhost:5173

Postman

Import /postman/GenAI-Agent.collection.postman.json and /postman/GenAI-Agent.local.postman_environment.json.

Select the environment, set:

base_url = http://127.0.0.1:8000

api_key = <your backend API_KEY>

Test:

Analyze Blogs → 200 OK

Recommend Keywords → 200 OK

Guardian Review (if included) → 200 OK


---

# What **REPORT.md** must contain

- **Assignment 1**  
  - Design choices (model, prompts, token efficiency)  
  - API schemas & examples  
  - Scoring logic (readability/relevance/overall, 0–100)  
  - Edge cases + mock fallback (with `DISABLE_OPENAI=true`)  
  - Test instructions (Postman + curl)
- **Assignment 2 — Editorial Guardian Agent** (the section I gave you)  
  - Feature identification  
  - Agent architecture & pseudocode  
  - Impact & Risks table  
  - Example API I/O  

> Paste the section I wrote for you straight into `REPORT.md`. Add your own screenshots under `/screenshots` and reference them.

---

# Windows: make the ZIP safely (no secrets)

1) Ensure you **do not** include real `.env` files. Only the samples:
   - `backend/.env.example`
   - `frontend/.env.local.sample`

2) From the folder **that contains** `backend/`, `frontend/`, `REPORT.md`, etc.:

```powershell
$Name = "LawVriksh_GenAI_<YourName>"
$Src  = ".\lawvriksh-genai-submission"
Compress-Archive -Path "$Src\*" -DestinationPath ".\$Name.zip" -Force