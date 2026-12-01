# RiskForge Analytics
Python analytics, market-data, AI regime-analysis, and API layer for the RiskForge C++ risk engine.
## Install
```bash
cmake --install build/release --prefix build/install
CMAKE_PREFIX_PATH="$PWD/build/install" \
python -m pip install -e 'analytics[dev]'
```
## Test
```bash
python -m pytest analytics/tests -q
```
## Run locally
```bash
RISKFORGE_ENV=development \
python -m riskforge
```
Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
## Production configuration
```bash
RISKFORGE_ENV=production \
RISKFORGE_API_KEY="your-secret-key" \
RISKFORGE_ALLOWED_ORIGINS="https://your-frontend-domain.com" \
python -m riskforge
```
Production disables `/docs`, `/redoc`, and `/openapi.json`.
## Endpoints
```text
GET  /health
GET  /instruments/search
GET  /instruments/{symbol}/regime
POST /portfolio/forecast
```
Protected endpoints require the `X-API-Key` header when `RISKFORGE_API_KEY` is configured.
## Market-regime analysis
The regime endpoint loads historical prices, extracts annualized return, annualized volatility, drawdown, and momentum features, and returns an explainable classification:
```json
{
  "symbol": "IBM",
  "regime": "normal",
  "confidence": 0.72,
  "features": {
    "annualized_return": 0.08,
    "annualized_volatility": 0.20,
    "maximum_drawdown": -0.15,
    "momentum": 0.04,
    "observation_count": 100
  },
  "drivers": [
    "mixed market indicators"
  ]
}
```
The classifier supports `calm`, `normal`, and `stressed` regimes. Short histories use the deterministic explainable fallback. Longer histories use rolling feature windows and a deterministic NumPy clustering model.
## Testing
The analytics suite currently contains 104 passing tests covering providers, portfolio workflows, API behavior, security, regime features, regime classification, learned clustering, and application wiring.