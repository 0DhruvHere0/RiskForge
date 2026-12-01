# RiskForge
RiskForge is a quantitative risk platform built around a C++20 numerical engine, a Python analytics layer, and a Rust service gateway. It supports Monte Carlo simulation, portfolio analysis, options pricing, advanced stochastic models, historical backtesting, and market-data integration.
## Architecture
```mermaid
flowchart LR
    U[Web Frontend] --> R[Rust Gateway]
    R --> P[Python Analytics API]
    P --> C[C++ Risk Engine]
    P --> M[Market Data Providers]
    M --> P
```
| Layer | Responsibility | Technology | Status |
|---|---|---|---|
| Numerical engine | Simulation, pricing, risk, and backtesting | C++20 | Complete |
| Analytics layer | Python API, providers, workflows, and forecasting | Python, NumPy, FastAPI | Complete for current scope |
| Service gateway | Routing, validation, readiness, errors, and tracing | Rust, Axum, Tokio | Complete for current scope |
| Containerization | Reproducible gateway image | Docker | Complete |
| AI layer | Market-regime classification and explanations | Python, NumPy | Complete for current scope |
| Web frontend | Portfolio dashboard and visualizations | Planned | Later |
## Current release milestones
| Release | Scope | Status |
|---|---|---|
| `v0.1.0-cpp` | C++ engine preview | Complete |
| `v0.2.0-python` | Python analytics backend preview | Complete |
| `v0.3.0-rust` | Rust gateway preview | Complete for current scope |
| `v0.4.0-ai` | AI market-regime analysis | Complete for current scope |
## Main capabilities
| Area | Capabilities |
|---|---|
| Randomness | Philox4x32-10, open-interval uniforms, AS241 normal quantiles, Student-t sampling |
| Simulation | Single-asset and multi-asset GBM, parallel Monte Carlo, stochastic volatility, jump diffusion |
| Risk | Value at Risk, Expected Shortfall, confidence intervals, portfolio risk, parallel portfolio risk |
| Options | Black-Scholes pricing, calls, puts, Greeks, implied volatility, volatility surfaces, Monte Carlo options |
| Backtesting | Historical returns, rolling risk, volatility, drawdown, Sharpe ratio, VaR backtesting, coverage tests |
| Scenarios | Stress scenarios, stress grids, GBM calibration, risk comparison, CSV reporting |
| Market data | Alpha Vantage equities/ETFs, AMFI search/latest NAV, MFAPI historical mutual-fund NAV |
| AI insights | Rolling features, deterministic fallback classification, NumPy clustering, confidence, and regime drivers |
| Packaging | Installable CMake package, Python editable package, Rust service, Docker image |
## Repository structure
```text
RiskForge/
├── include/       Public C++ headers
├── src/           C++ implementation
├── tests/         C++ tests
├── benchmarks/    Google Benchmark programs
├── tools/         Development utilities
├── analytics/     Python bindings, analytics, API, and data providers
├── rust/          Rust gateway service
├── docs/          Architecture, build, testing, and phase documentation
└── .github/       Continuous integration workflows
```
## Request flow
```mermaid
sequenceDiagram
    participant Client
    participant Gateway as Rust Gateway
    participant API as Python Analytics
    participant Data as Market Data
    participant Engine as C++ Engine
    Client->>Gateway: POST /portfolio/forecast
    Gateway->>Gateway: Validate request
    Gateway->>API: Forward forecast request
    API->>Data: Load historical prices
    Data-->>API: Historical price series
    API->>Engine: Run simulation and risk calculations
    Engine-->>API: Forecast distribution
    API-->>Gateway: Forecast summary
    Gateway-->>Client: JSON response
```
## C++ quick start
```bash
cmake --fresh --preset debug
cmake --build --preset debug --parallel
ctest --preset debug --output-on-failure
```
## C++ release build and installation
```bash
cmake --fresh --preset release
cmake --build --preset release --parallel
ctest --preset release --output-on-failure
cmake --install build/release --prefix build/install
```
## Python analytics
Install the editable package from the repository root:
```bash
python -m pip install -e 'analytics[dev]'
python -m pytest analytics/tests -q
```
Copy `.env.example` to `.env` and add API keys for the providers you want to use. Start the Python API with:
```bash
RISKFORGE_HOST=127.0.0.1 \
RISKFORGE_PORT=8000 \
RISKFORGE_ENV=development \
python -m riskforge
```
Development documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
### Python API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check that the analytics service is alive |
| `GET` | `/instruments/search?query=IBM` | Search supported equities, ETFs, and mutual funds |
| `GET` | `/instruments/{symbol}/regime` | Classify an instrument's current market regime |
| `POST` | `/portfolio/forecast` | Generate a portfolio forecast summary |
## Rust gateway
Run the Python analytics service first, then start the Rust gateway:
```bash
cd rust
RUST_LOG=info \
RISKFORGE_ANALYTICS_URL=http://127.0.0.1:8000 \
RISKFORGE_HOST=127.0.0.1 \
RISKFORGE_PORT=9000 \
cargo run
```
### Rust gateway endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check that the gateway process is alive |
| `GET` | `/ready` | Check gateway-to-analytics connectivity |
| `POST` | `/portfolio/forecast` | Validate and forward a forecast request |
Run Rust tests with:
```bash
cargo test
```
## Docker
Build and run the Rust gateway image:
```bash
cd rust
docker build -t riskforge-service .
docker run --rm \
  -p 9000:9000 \
  -e RISKFORGE_ANALYTICS_URL=http://host.docker.internal:8000 \
  riskforge-service
```
The container listens on port `9000` and uses a minimal Debian runtime image.
## Verification status
| Verification | Result |
|---|---|
| C++ test suite | 246 passing tests |
| Python test suite | 104 passing tests |
| Rust test suite | Passing |
| C++ debug CI | Passing |
| C++ release verification | Passing |
| Sanitizer CI | Passing |
| CMake package consumer | Passing |
| Rust Docker build | Passing |
## Benchmark visualization
The repository contains benchmark programs for Monte Carlo, advanced models, and historical backtesting. After collecting a benchmark run, add the generated chart here:
```text
docs/images/benchmark-runtime.png
```
Recommended chart: runtime on the y-axis versus simulated path count on the x-axis, with separate lines for serial and parallel execution.
```mermaid
xychart-beta
    title "Simulation runtime by path count"
    x-axis "Paths" [1000, 10000, 100000, 1000000]
    y-axis "Runtime" 0 --> 100
    line "Serial" [5, 18, 62, 100]
    line "Parallel" [4, 10, 28, 55]
```
The chart above is an illustrative placeholder. Replace it with measured benchmark values before treating it as a performance claim.
## Roadmap
1. Build the portfolio dashboard and simulation visualizations.
2. Add broker import integrations and persistent user portfolios.
3. Add production authentication, database storage, monitoring, deployment, and rate limiting.
4. Promote the integrated product to `v1.0.0` after production verification.
## Documentation
- [Build guide](docs/build.md)
- [Installation guide](docs/installation.md)
- [C++ API](docs/cpp-api.md)
- [Testing](docs/testing.md)
- [Benchmarks](docs/benchmarks.md)
- [Phase status](docs/phase-status.md)
- [Design decisions](docs/decisions.md)
## License
License terms should be added before public distribution.