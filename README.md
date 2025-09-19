# Micro-Spend Leak Finder

**One-liner:** Upload your CSV → find the small, frequent spending habits quietly draining your wallet.

## Tech Stack
- **Backend:** Python 3.11, FastAPI, Uvicorn, Pydantic, Pandas
- **LLM:** `backend/app/llm_client.py` with `FakeLLM` fallback (uses `OPENAI_API_KEY` if provided)
- **Frontend:** React + Vite + TypeScript + Tailwind + Recharts
- **Packaging:** Dockerfile (backend serves built frontend)
- **Testing:** pytest (backend)

## Local Dev (PyCharm / terminal)
### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Backend runs at `http://localhost:8000`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend at `http://localhost:5173` proxies `/api` to `localhost:8000`.

### Using OpenAI (optional)
Set `OPENAI_API_KEY` in your environment to use a real LLM. Without it, the app uses `FakeLLM` which generates clear, deterministic stories.

## Build & Run (Docker)
```bash
docker build -t micro-spend-leak-finder .
docker run -p 8000:8000 micro-spend-leak-finder
```
Then open `http://localhost:8000` (served if you built the frontend inside the image).

## CSV Requirements
Minimum columns:
- `amount` (float, positive or negative)
- `description` (string)
- `category` (optional)
- `date` (optional; improves the story period)

The app lets you map columns after upload. Extra columns are ignored.

## API Endpoints
- `POST /api/upload_csv` → returns `dataset_id` + preview rows
- `POST /api/analyze/{dataset_id}` → detect small spends + LLM summary
- `GET  /api/insights/{dataset_id}` → totals, clusters, story
- `POST /api/nlq/{dataset_id}` → naive NLQ (e.g., "How much on coffee this month?")

## How It Works
1. CSV → Pandas, normalized to schema (see `app/analyzer.py`).
2. `is_small` where `2 ≤ abs(amount) ≤ 15` (configurable).
3. Group small spends by merchant `normalized_merchant` → clusters (count, avg, total).
4. Totals and clusters feed the LLM prompt to generate a 3–5 sentence story.

## Tests
```bash
cd backend
pytest
```

## Example CSVs
- `examples/sample_transactions.csv` – seeded with Starbucks/Foodpanda/Grab for quick testing.

## Deploy on Render
- Push to GitHub.
- Connect repo to Render; it will detect `render.yaml` and Dockerfile. Set `OPENAI_API_KEY` in Render if desired.

---

### Folder Structure
```
backend/
  app/
    analyzer.py
    llm_client.py
    main.py
  tests/
    test_detection.py
    test_clusters.py
    test_story_prompt.py
  requirements.txt
frontend/
  src/
    pages/UploadPage.tsx
    pages/ResultsPage.tsx
    main.tsx
    index.css
  index.html
  package.json
  vite.config.ts
Dockerfile
render.yaml
README.md
```
