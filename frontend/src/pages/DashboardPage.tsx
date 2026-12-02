import ForecastChart from "../components/ForecastChart";
import HoldingsTable from "../components/HoldingsTable";
import Metric from "../components/Metric";
import { Holding } from "../types";
import { portfolioMetrics } from "../data";
function DashboardPage({
  holdings
}:{
  holdings:Holding[];
}){
  return (
    <>
      <section className="page-heading">
        <div>
          <p className="eyebrow">
            PORTFOLIO DASHBOARD
          </p>
          <h1>
            Dhruv's Long-Term Portfolio
          </h1>
          <p className="muted">
            Data updated from connected market providers
          </p>
        </div>
        <button className="primary-button">
          + Add investment
        </button>
      </section>
      <section className="metric-grid">
        {portfolioMetrics.map((metric)=>(
          <Metric
            key={metric.label}
            {...metric}
          />
        ))}
      </section>
      <section className="dashboard-grid">
        <div className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h2>
                Portfolio forecast
              </h2>
              <p className="muted">
                Historical performance and simulated future range
              </p>
            </div>
            <select defaultValue="10Y">
              <option>
                1Y
              </option>
              <option>
                5Y
              </option>
              <option>
                10Y
              </option>
            </select>
          </div>
          <ForecastChart />
        </div>
        <div className="panel regime-panel">
          <div className="panel-heading">
            <h2>
              Current regime
            </h2>
            <span className="status normal">
              NORMAL
            </span>
          </div>
          <div className="confidence">
            72%
          </div>
          <p className="muted">
            Confidence
          </p>
          <ul className="driver-list">
            <li>
              Moderate volatility
            </li>
            <li>
              Contained drawdown
            </li>
            <li>
              Positive momentum
            </li>
          </ul>
        </div>
      </section>
      <section className="panel holdings-panel">
        <div className="panel-heading">
          <div>
            <h2>
              Holdings
            </h2>
            <p className="muted">
              Your connected investments
            </p>
          </div>
          <button className="secondary-button">
            View portfolio
          </button>
        </div>
        <HoldingsTable 
          holdings={holdings}
        />
      </section>
    </>
  );
}
export default DashboardPage;