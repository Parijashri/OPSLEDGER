# OpsLedger
Support agent that answers from policy, proposes refunds and never refunds an order twice.

## Design
The model reads and proposes. `rules.py` decides, and only the Confirm click executes.

| File | Job |
|---|---|
| `rules.py` | Dates, tiers, fees |
| `tools.py` | Database, idempotency, retries, compensation, Chaos Mode |
| `agent.py` | Tool loop (max 5), keyword search, grounding check, trace |
| `api/index.py`, `public/index.html` | Vercel API and UI |
| `db_pg.py` | PostgreSQL adapter |

## Run
Set the variables in `.env.example` (in your shell or in Vercel). Tests: `python -m unittest test_core`. Evals: `python evals.py`.

## Eval results
_Paste the table from a run with a real model here._

## Known limits
No customer login. The defect claim is taken on the customer's word. The payment gateway is simulated. The grounding check matches citation names and numbers, not meaning.

## Post-mortem
_To be written by me: two real failures the evals caught, and the exact fixes._
