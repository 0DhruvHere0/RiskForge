import { useState } from "react";
type Page="dashboard"|"portfolio"|"research"|"analysis";
const holdings=[
  {
    symbol:"IBM",
    name:"International Business Machines",
    type:"Equity",
    value:"₹49,616",
    returnValue:"+8.0%",
    regime:"CALM"
  },
  {
    symbol:"HDFC MF",
    name:"HDFC Banking & PSU Fund",
    type:"Mutual Fund",
    value:"₹74,884",
    returnValue:"+15.3%",
    regime:"NORMAL"
  }
];
function Login(
  {
    onLogin
  }:{
    onLogin:()=>void
  }
){
  return (
    <main className="login-page">
      <section className="login-panel">
        <div className="brand">
          RISK<span>FORGE</span>
        </div>
        <p className="eyebrow">
          QUANTITATIVE PORTFOLIO ANALYTICS
        </p>
        <h1>
          Understand your portfolio.
        </h1>
        <p className="muted">
          Forecast long-term outcomes, measure risk, and understand current market conditions.
        </p>
        <label>
          Email
        </label>
        <input
          type="email"
          placeholder="you@example.com"
        />
        <label>
          Password
        </label>
        <input
          type="password"
          placeholder="••••••••"
        />
        <button
          className="primary-button"
          onClick={onLogin}
        >
          Sign in
        </button>
        <button className="text-button">
          Forgot password?
        </button>
      </section>
    </main>
  );
}
function Metric(
  {
    label,
    value,
    detail,
    positive=false
  }:{
    label:string;
    value:string;
    detail:string;
    positive?:boolean
  }
){
  return (
    <div className="metric">
      <p className="eyebrow">
        {label}
      </p>
      <strong>
        {value}
      </strong>
      <span className={positive?"positive":""}>
        {detail}
      </span>
    </div>
  );
}
function ForecastChart(){
  return (
    <div className="forecast-chart">
      <div className="chart-axis">
        <span>
          ₹2.5L
        </span>
        <span>
          ₹1.8L
        </span>
        <span>
          ₹1.1L
        </span>
      </div>
      <svg
        viewBox="0 0 800 260"
        role="img"
        aria-label="Portfolio forecast chart"
      >
        <path
          className="grid-line"
          d="M40 40H770M40 110H770M40 180H770M40 230H770"
        />
        <path
          className="forecast-band"
          d="M400 178 C520 150 640 75 770 35 L770 180 C640 190 520 200 400 178Z"
        />
        <path
          className="historical-line"
          d="M40 218 C100 210 130 215 180 195 S270 205 320 185 S370 180 400 178"
        />
        <path
          className="forecast-line"
          d="M400 178 C520 164 640 120 770 92"
        />
        <line
          className="today-line"
          x1="400"
          y1="20"
          x2="400"
          y2="235"
        />
      </svg>
      <div className="chart-labels">
        <span>
          2021
        </span>
        <span>
          Today
        </span>
        <span>
          +5Y
        </span>
        <span>
          +10Y
        </span>
      </div>
    </div>
  );
}
function Holdings(){
  return (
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
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>
                Asset
              </th>
              <th>
                Type
              </th>
              <th>
                Value
              </th>
              <th>
                Return
              </th>
              <th>
                Regime
              </th>
            </tr>
          </thead>
          <tbody>
            {holdings.map((holding)=>(
              <tr key={holding.symbol}>
                <td>
                  <strong>
                    {holding.symbol}
                  </strong>
                  <small>
                    {holding.name}
                  </small>
                </td>
                <td>
                  {holding.type}
                </td>
                <td>
                  {holding.value}
                </td>
                <td className="positive">
                  {holding.returnValue}
                </td>
                <td>
                  <span className="status normal">
                    {holding.regime}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
function Dashboard(){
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
        <Metric
          label="Current value"
          value="₹1,24,500"
          detail="+12.4% all time"
          positive
        />
        <Metric
          label="Invested value"
          value="₹1,10,700"
          detail="2 holdings"
        />
        <Metric
          label="Total return"
          value="+₹13,800"
          detail="+12.4%"
          positive
        />
        <Metric
          label="10-year median forecast"
          value="₹2,18,300"
          detail="10,000 paths"
        />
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
      <Holdings />
    </>
  );
}
function App(){
  const [loggedIn,setLoggedIn]=useState(false);
  const [page,setPage]=useState<Page>("dashboard");
  const [dark,setDark]=useState(true);
  if(!loggedIn){
    return (
      <Login
        onLogin={()=>setLoggedIn(true)}
      />
    );
  }
  return (
    <div className={dark?"app dark":"app light"}>
      <header className="topbar">
        <div className="brand">
          RISK<span>FORGE</span>
        </div>
        <nav>
          {(
            [
              "dashboard",
              "portfolio",
              "research",
              "analysis"
            ] as Page[]
          ).map((item)=>(
            <button
              key={item}
              className={page===item?"active":""}
              onClick={()=>setPage(item)}
            >
              {item}
            </button>
          ))}
        </nav>
        <div className="top-actions">
          <input
            placeholder="Search asset / ticker"
          />
          <button
            onClick={()=>setDark(!dark)}
          >
            {dark?"Light":"Dark"}
          </button>
          <span className="profile">
            DG
          </span>
        </div>
      </header>
      <main className="content">
        {page==="dashboard"&&(
          <Dashboard />
        )}
        {page!=="dashboard"&&(
          <Dashboard />
        )}
      </main>
    </div>
  );
}
export default App;