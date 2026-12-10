# MatchEval

MatchEval is an independent, synthetic-data proof of concept for regression-testing AI candidate–job matching systems. It is not affiliated with or integrated into Elip AI.

## What is implemented

- A reproducible synthetic benchmark (10 candidates, 30 jobs, pair labels and intentional edge cases).
- Baseline keyword matching and a constraint-aware strategy.
- Deterministic degree, country, remote, compensation, availability and graduation checks.
- Explanation-claim grounding inspection, ranking/constraint/grounding metrics, regression gates and SQLite persistence.
- FastAPI API (including Swagger at `/docs`) and an offline-mode Next dashboard.

```mermaid
flowchart LR
  D[Synthetic candidates + jobs] --> M[Matching strategy]
  M --> E[Eligibility / relevance / grounding evaluators]
  E --> X[Metrics + regression]
  X --> S[(SQLite)]
  S --> UI[Dashboard / API]
```

## Run locally

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

In another terminal:

```powershell
cd frontend
npm.cmd install
$env:NEXT_PUBLIC_API_URL='http://localhost:8000'
npm.cmd run dev
```

Open `http://localhost:3000`; API docs are at `http://localhost:8000/docs`.

## Test

```powershell
cd backend
pytest -q
```

## Metrics and limitations

Metrics are calculated only from persisted recommendations and the synthetic labels: constraint-violation rate is failed findings / recommendations; Precision@K is relevant recommended roles / K; grounding rate is supported claims / assessed claims; and false-rejection rate is relevant, eligible benchmark roles omitted from the returned Top-K / all relevant eligible benchmark roles. Unknown eligibility is kept distinct from failure. Live Gemini/Groq/OpenAI-compatible provider calls are intentionally not wired in this no-credit MVP.

## 60-second demo

1. Start the API and dashboard in offline mode.
2. Run **Baseline v1**, then inspect its metrics and saved run.
3. Run **Constraint-aware v1**; it filters candidates/jobs that violate degree, geography, pay and hours constraints.
4. Use `/docs` to call the comparison endpoint with the two run IDs and show the regression verdict.
5. Open the run detail API to show violation evidence and the deliberately unsupported Kubernetes claim detected in the baseline fixture.

An existing matching service can adapt by emitting MatchEval's `Recommendation` schema, then submitting those results to the evaluators rather than using the included strategies.
