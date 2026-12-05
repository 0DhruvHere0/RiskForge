# RiskForge Market Regime Model
RiskForge classifies market conditions into three regimes:
- `calm`
- `normal`
- `stressed`
## Features
The classifier uses:
- Annualized return
- Annualized volatility
- Maximum drawdown
- Price momentum
- Observation count
All prices must be finite and strictly positive.
## Classification
The deterministic classifier marks a period as:
- `stressed` when at least two stress signals are present.
- `calm` when at least two calm signals are present.
- `normal` otherwise.
Stress signals include high volatility, severe drawdown, and negative momentum.
Calm signals include low volatility, limited drawdown, and non-negative momentum.
## Confidence
Confidence is bounded between `0.0` and `1.0`.
The confidence value represents the strength of the available classification signals. It is not a guarantee of future market performance.
## Backtesting
The regime backtest evaluates the service over expanding historical windows.
It reports:
- Regime observations
- Regime counts
- Number of regime transitions
- Average classification confidence
Backtesting is used to verify model stability across historical periods. It does not measure investment returns or guarantee predictive accuracy.