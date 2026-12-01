# RiskForge Decisions
## Phase 1
### Quantile confidence interval
Empirical quantile confidence intervals use the order-statistic/binomial-index method with a normal approximation. Moderate-size debug runs may retain the full P&L sample for validation.
### Coverage testing
Coverage tests use deterministic seed lists and accept a range rather than asserting exactly 95% coverage. The 200-seed acceptance range is 91%–99%.
The offline 1000-seed result was:
- Covered seeds: 948
- Total seeds: 1000
- Observed coverage: 94.8%
### Sanitizers
AddressSanitizer and UndefinedBehaviorSanitizer run in GitHub Actions using a Debug build.
## Phase 2–4
### Determinism
Philox-based deterministic streams and deterministic reduction tests are required for reproducible simulations and parallel execution.
### Advanced models
Student-t, stochastic-volatility, and jump-diffusion models remain separate from the baseline GBM implementation so the baseline engine stays easy to validate.
### Options
Black-Scholes analytical prices and Greeks are retained as oracles for Monte Carlo option tests.
## Phase 5
### Historical data
Historical returns, rolling risk, volatility, drawdown, Sharpe ratio, stress scenarios, and VaR backtesting are implemented in the C++ engine and exposed through Python.
### Market-data providers
Provider interfaces are separated from provider implementations. CSV and in-memory providers support deterministic tests without network access.
Alpha Vantage is used for stock and ETF search/history during development. API responses are checked for provider error messages and compact daily history is used for compatibility with free keys.
AMFI is used for Indian mutual-fund search and latest NAV discovery. Its historical NAV page returns an ASP.NET HTML form rather than a direct text response, so MFAPI is used for historical NAV retrieval by AMFI scheme code.
## Phase 6
### Python and Rust boundaries
Python owns analytics orchestration, provider integration, and FastAPI endpoints. Rust owns the gateway, request validation, upstream forwarding, readiness checks, and service-level configuration.
### Production documentation
FastAPI documentation is enabled in development and disabled in production using `RISKFORGE_ENV=production`. The health endpoint remains public for service checks.
### Security
Configured API keys are sent through the `X-API-Key` header. Local `.env` files are ignored and `.env.example` contains placeholders only. Full user authentication and broker OAuth are future product work.
### Containers
The Rust gateway uses a multi-stage Docker build and Rustls instead of native OpenSSL dependencies. Rust build artifacts under `rust/target/` are ignored.
## AI Market-Regime Analysis
### Feature set
The first regime-analysis release uses annualized return, annualized volatility, maximum drawdown, momentum, and observation count. These features are interpretable and can be shown directly to users as regime drivers.
### Explainability
The initial output is limited to three regimes: `calm`, `normal`, and `stressed`. Every result includes a confidence score and human-readable drivers such as elevated volatility, significant drawdown, or negative momentum.
### Model choice
The first learned model is implemented with NumPy rather than adding scikit-learn. It uses deterministic clustering over rolling feature windows, making local tests reproducible and keeping the package lightweight. A future version may compare this baseline with Gaussian-mixture or supervised models.
### Short-history fallback
When an instrument does not have enough observations to build rolling windows, the service uses an explainable threshold classifier instead of returning an unreliable learned prediction.
### API boundary
Regime analysis remains in Python because it owns historical-data access, feature engineering, and analytics orchestration. Rust forwards requests and continues to own gateway validation, readiness, and upstream service communication.