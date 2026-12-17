import { useEffect, useState } from "react";
import ForecastChart from "./components/ForecastChart";
import HoldingsTable from "./components/HoldingsTable";
import Metric from "./components/Metric";
import AnalysisPage from "./pages/AnalysisPage";
import PortfolioPage from "./pages/PortfolioPage";
import ResearchPage from "./pages/ResearchPage";
import {
  clearAccessToken,
  addHolding,
  createPortfolio,
  getAccessToken,
  loadCurrentUser,
  loadForecast,
  loadInstrumentQuote,
  loadPortfolios,
  loadRegime,
  loginUser,
  saveAccessToken
} from "./api";
import {
  AuthUser,
  PortfolioResponse,
  PortfolioForecastResponse,
  RegimeResponse
} from "./api-types";
import { Holding, Page } from "./types";
function money(value:number,currency="INR"){
  if(currency==="INR"){
    return `₹${Math.round(value).toLocaleString("en-IN")}`;
  }
  return `${currency} ${Math.round(value).toLocaleString("en-US")}`;
}
function portfolioCurrency(holdings:Holding[]):string{
  const currencies=[
    ...new Set(
      holdings.map((holding)=>holding.currency||"INR")
    )
  ];
  return currencies.length===1?currencies[0]:"MIXED";
}
function mapPortfolioHoldings(portfolio:PortfolioResponse|undefined):Holding[]{
  if(!portfolio){
    return [];
  }
  return portfolio.holdings.map((holding)=>{
    const quantity=Number(holding.quantity);
    const purchasePriceValue=Number(holding.purchase_price);
    const type=holding.instrument_type.toLowerCase()==="equity"
      ?"Equity"
      :"Mutual Fund";
    return {
      symbol:holding.symbol,
      name:holding.symbol,
      type,
      value:`${holding.currency} ${purchasePriceValue.toLocaleString("en-IN")}`,
      returnValue:"0.0%",
      regime:"NORMAL",
      quantity,
      purchasePrice:`${holding.currency} ${purchasePriceValue.toLocaleString("en-IN")}`,
      currentPrice:`${holding.currency} ${purchasePriceValue.toLocaleString("en-IN")}`,
      purchasePriceValue,
      currentPriceValue:purchasePriceValue,
      currency:holding.currency,
      valueAmount:quantity*purchasePriceValue,
      returnPercent:0,
      drift:0.05,
      volatility:0.2,
      historyStart:"2026-11-01",
      historyEnd:"2026-11-30"
    };
  });
}
async function hydrateHoldingQuotes(holdings:Holding[]):Promise<Holding[]>{
  return Promise.all(
    holdings.map(async (holding)=>{
      try{
        const quote=await loadInstrumentQuote(holding.symbol);
        const currentPriceValue=quote.price;
        const valueAmount=holding.quantity*currentPriceValue;
        const returnPercent=holding.purchasePriceValue>0
          ?((currentPriceValue-holding.purchasePriceValue)/holding.purchasePriceValue)*100
          :0;
        return {
          ...holding,
          currentPrice:money(currentPriceValue,quote.currency),
          currentPriceValue,
          currency:quote.currency,
          value:money(valueAmount,quote.currency),
          valueAmount,
          returnValue:`${returnPercent>=0?"+":""}${returnPercent.toFixed(1)}%`,
          returnPercent
        };
      }catch{
        return holding;
      }
    })
  );
}
function Login({onLogin}:{onLogin:(user:AuthUser)=>void}){
  const [email,setEmail]=useState("");
  const [password,setPassword]=useState("");
  const [message,setMessage]=useState("");
  const [loading,setLoading]=useState(false);
  async function submitLogin(){
    if(!email.trim()||!password.trim()){
      setMessage("Enter your email and password to continue.");
      return;
    }
    if(!/^\S+@\S+\.\S+$/.test(email.trim())){
      setMessage("Enter a valid email address.");
      return;
    }
    if(password.length<8){
      setMessage("Password must contain at least 8 characters.");
      return;
    }
    setLoading(true);
    setMessage("");
    try{
      const token=await loginUser({
        email:email.trim(),
        password
      });
      saveAccessToken(
        token.access_token
      );
      const user=await loadCurrentUser();
      onLogin(user);
    }catch(error){
      const rawMessage=error instanceof Error
        ? error.message
        : "";
      if(rawMessage.includes(
        "/auth/login returned 401"
      )){
        setMessage(
          "We couldn't sign you in. Check your email and password and try again."
        );
      }else{
        setMessage(
          "We couldn't sign you in right now. Please try again."
        );
      }
    }finally{
      setLoading(false);
    }
  }
  return (
    <main className="login-page">
      <div className="login-graph">
        <svg
          viewBox="0 0 900 500"
          role="img"
          aria-label="Quantitative market simulation background"
        >
          <path
            className="login-grid"
            d="M0 100H900M0 200H900M0 300H900M0 400H900M100 0V500M300 0V500M500 0V500M700 0V500"
          />
          <path
            className="login-line login-line-one"
            d="M0 390 C100 350 120 410 210 300 S320 360 410 230 S520 280 610 170 S760 210 900 70"
          />
          <path
            className="login-line login-line-two"
            d="M0 430 C120 400 170 420 270 350 S390 390 480 320 S620 350 720 260 S820 280 900 220"
          />
          <path
            className="login-band"
            d="M0 390 C100 350 120 410 210 300 S320 360 410 230 S520 280 610 170 S760 210 900 70 L900 180 C760 310 650 270 610 250 S520 350 410 330 S320 430 210 390 S100 460 0 450Z"
          />
        </svg>
      </div>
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
          value={email}
          onChange={(event)=>setEmail(event.target.value)}
          onKeyDown={(event)=>{
            if(event.key==="Enter"){
              void submitLogin();
            }
          }}
          required
          placeholder="you@example.com"
        />
        <label>
          Password
        </label>
        <input
          type="password"
          value={password}
          onChange={(event)=>setPassword(event.target.value)}
          onKeyDown={(event)=>{
            if(event.key==="Enter"){
              void submitLogin();
            }
          }}
          required
          placeholder="••••••••"
        />
        <button
          className="primary-button"
          onClick={()=>void submitLogin()}
          disabled={loading}
        >
          {loading?"Signing in...":"Sign in"}
        </button>
        <button
          className="text-button"
          onClick={()=>setMessage("Password reset is not configured for this local demo.")}
        >
          Forgot password?
        </button>
        {message&&(
          <p className="login-message" role="alert">
            {message}
          </p>
        )}
      </section>
    </main>
  );
}
function Dashboard({holdings,onAddInvestment}:{holdings:Holding[];onAddInvestment:()=>void}){
  const [horizon,setHorizon]=useState(10);
  const [forecast,setForecast]=useState<PortfolioForecastResponse>();
  const [regime,setRegime]=useState<RegimeResponse>();
  const [lastUpdated,setLastUpdated]=useState("");
  useEffect(()=>{
    if(holdings.length===0){
      return;
    }
    let active=true;
    const firstHolding=holdings[0];
    async function loadDashboard(){
      try{
        const request={
          holdings:holdings.map((holding)=>({
            symbol:holding.symbol,
            quantity:holding.quantity,
            purchase_price:holding.purchasePriceValue,
            current_price:holding.currentPriceValue,
            drift:holding.drift,
            volatility:holding.volatility
          })),
          start:firstHolding.historyStart,
          end:firstHolding.historyEnd,
          horizon,
          path_count:1000,
          seed:42
        };
        const [forecastResult,regimeResult]=await Promise.all([
          loadForecast(request),
          loadRegime(
            firstHolding.symbol,
            firstHolding.historyStart,
            firstHolding.historyEnd
          )
        ]);
        if(active){
          setForecast(forecastResult);
          setRegime(regimeResult);
          setLastUpdated(
            new Date().toLocaleTimeString([], {
              hour:"2-digit",
              minute:"2-digit"
            })
          );
        }
      }catch{
        if(active){
          setForecast(undefined);
          setRegime(undefined);
        }
      }
    }
    void loadDashboard();
    return ()=>{
      active=false;
    };
  },[holdings,horizon]);
  const currentValue=holdings.reduce(
    (total,holding)=>total+holding.valueAmount,
    0
  );
  const investedValue=holdings.reduce(
    (total,holding)=>total+holding.purchasePriceValue*holding.quantity,
    0
  );
  const totalReturn=currentValue-investedValue;
  const returnPercent=investedValue>0
    ?(totalReturn/investedValue)*100
    :0;
  const displayCurrency=portfolioCurrency(holdings);
  const equityValue=holdings
    .filter((holding)=>holding.type==="Equity")
    .reduce((total,holding)=>total+holding.valueAmount,0);
  const fundValue=holdings
    .filter((holding)=>holding.type==="Mutual Fund")
    .reduce((total,holding)=>total+holding.valueAmount,0);
  const equityPercent=currentValue>0
    ?(equityValue/currentValue)*100
    :0;
  const fundPercent=currentValue>0
    ?(fundValue/currentValue)*100
    :0;
  return (
    <>
      <section className="portfolio-strip">
        <div>
          <p className="eyebrow">
            ACTIVE PORTFOLIO
          </p>
          <h1>
            Dhruv's Long-Term Portfolio
          </h1>
        </div>
        <div className="portfolio-context">
          <span>
            BASE CURRENCY: <strong>INR</strong>
          </span>
          <span>
            BENCHMARK: <strong>NONE</strong>
          </span>
          <span>
            HORIZON: <strong>{horizon}Y</strong>
          </span>
          <span className="data-live">
            ● {lastUpdated?`UPDATED ${lastUpdated}`:"UPDATING"}
          </span>
        </div>
      </section>
      <section className="page-heading">
        <div>
          <p className="eyebrow">
            PORTFOLIO DASHBOARD
          </p>
          <p className="muted">
            Long-term performance, risk, and forecast overview
          </p>
        </div>
        <button
          className="primary-button"
          onClick={onAddInvestment}
        >
          + Add investment
        </button>
      </section>
      <section className="metric-grid">
        <Metric
          label="Current value"
          value={displayCurrency==="MIXED"?"Mixed currencies":money(currentValue,displayCurrency)}
          detail={`${returnPercent.toFixed(1)}% all time`}
          positive
        />
        <Metric
          label="Invested value"
          value={displayCurrency==="MIXED"?"FX required":money(investedValue,displayCurrency)}
          detail={`${holdings.length} holdings`}
        />
        <Metric
          label="Total return"
          value={displayCurrency==="MIXED"?"FX required":`+${money(totalReturn,displayCurrency)}`}
          detail={`+${returnPercent.toFixed(1)}%`}
          positive
        />
        <Metric
          label={`${horizon}-year median forecast`}
          value={forecast?money(forecast.median_value,displayCurrency):"—"}
          detail="1,000 simulations · 48 shown"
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
            <select
              value={`${horizon}Y`}
              onChange={(event)=>setHorizon(Number(event.target.value.replace("Y","")))}
            >
              <option value="2Y">
                2Y
              </option>
              <option value="5Y">
                5Y
              </option>
              <option value="10Y">
                10Y
              </option>
            </select>
          </div>
          <ForecastChart
            lower={forecast?.lower_value}
            upper={forecast?.upper_value}
            paths={forecast?.sample_paths}
            historicalValues={forecast?.historical_values}
            currency={displayCurrency}
          />
          <div className="forecast-summary">
            <div>
              <span className="muted">
                Lower estimate
              </span>
              <strong>
                {forecast?money(forecast.lower_value,displayCurrency):"—"}
              </strong>
            </div>
            <div>
              <span className="muted">
                Median estimate
              </span>
              <strong>
                {forecast?money(forecast.median_value,displayCurrency):"—"}
              </strong>
            </div>
            <div>
              <span className="muted">
                Upper estimate
              </span>
              <strong className="positive">
                {forecast?money(forecast.upper_value,displayCurrency):"—"}
              </strong>
            </div>
          </div>
        </div>
        <div className="panel regime-panel">
          <div className="panel-heading">
            <h2>
              Current regime
            </h2>
            <span className="status normal">
              {regime?.regime.toUpperCase()||"—"}
            </span>
          </div>
          <div className="confidence">
            {regime?`${Math.round(regime.confidence*100)}%`:"—"}
          </div>
          <p className="muted">
            Model confidence
          </p>
          <ul className="driver-list">
            {(regime?.drivers||[
              "Waiting for volatility data",
              "Waiting for drawdown data",
              "Waiting for momentum data"
            ]).map((driver)=>(
              <li key={driver}>
                {driver}
              </li>
            ))}
          </ul>
        </div>
      </section>
      <section className="insight-grid">
        <div className="panel insight-panel">
          <p className="eyebrow">
            ALLOCATION
          </p>
          <strong>
            {holdings.length} ASSETS
          </strong>
          <div className="allocation-bar">
            <span
              className="allocation-equity"
              style={{width:`${equityPercent}%`}}
            />
            <span
              className="allocation-fund"
              style={{width:`${fundPercent}%`}}
            />
          </div>
          <div className="insight-row">
            <span>
              Equity
            </span>
            <strong>
              {equityPercent.toFixed(1)}%
            </strong>
          </div>
          <div className="insight-row">
            <span>
              Mutual funds
            </span>
            <strong>
              {fundPercent.toFixed(1)}%
            </strong>
          </div>
        </div>
        <div className="panel insight-panel">
          <p className="eyebrow">
            RISK SUMMARY
          </p>
          <strong>
            MODERATE
          </strong>
          <div className="insight-row">
            <span>
              Annualized volatility
            </span>
            <strong>
              14.28%
            </strong>
          </div>
          <div className="insight-row">
            <span>
              Maximum drawdown
            </span>
            <strong className="negative">
              -18.91%
            </strong>
          </div>
          <div className="insight-row">
            <span>
              Sharpe ratio
            </span>
            <strong>
              1.21
            </strong>
          </div>
        </div>
        <div className="panel insight-panel">
          <p className="eyebrow">
            NEXT ACTION
          </p>
          <strong>
            REVIEW ALLOCATION
          </strong>
          <p className="muted">
            Review diversification before adding another asset.
          </p>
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
        </div>
        <HoldingsTable holdings={holdings} />
      </section>
    </>
  );
}
function ProfilePage(){
  const [name,setName]=useState(()=>localStorage.getItem("riskforge-profile-name")||"Dhruv Gupta");
  const [email,setEmail]=useState(()=>localStorage.getItem("riskforge-profile-email")||"dhruv@example.com");
  const [currency,setCurrency]=useState(()=>localStorage.getItem("riskforge-profile-currency")||"INR");
  const [saved,setSaved]=useState(false);
  function saveProfile(){
    localStorage.setItem("riskforge-profile-name",name);
    localStorage.setItem("riskforge-profile-email",email);
    localStorage.setItem("riskforge-profile-currency",currency);
    setSaved(true);
  }
  return (
    <>
      <section className="page-heading">
        <div>
          <p className="eyebrow">
            ACCOUNT SETTINGS
          </p>
          <h1>
            Your profile
          </h1>
          <p className="muted">
            Manage your account and application preferences
          </p>
        </div>
      </section>
      <section className="profile-grid">
        <div className="panel profile-card">
          <div className="profile-avatar">
            DG
          </div>
          <h2>
            Dhruv Gupta
          </h2>
          <p className="muted">
            Portfolio owner
          </p>
        </div>
        <div className="panel profile-form">
          <h2>
            Personal information
          </h2>
          <label>
            Full name
          </label>
          <input
            className="form-input"
            value={name}
            onChange={(event)=>setName(event.target.value)}
          />
          <label>
            Email
          </label>
          <input
            className="form-input"
            value={email}
            onChange={(event)=>setEmail(event.target.value)}
            type="email"
          />
          <label>
            Base currency
          </label>
          <select
            className="form-input"
            value={currency}
            onChange={(event)=>setCurrency(event.target.value)}
          >
            <option>
              INR
            </option>
            <option>
              USD
            </option>
            <option>
              EUR
            </option>
          </select>
          <button
            className="primary-button"
            onClick={saveProfile}
          >
            Save changes
          </button>
          {saved&&(
            <p className="success-message">
              Profile saved on this device.
            </p>
          )}
        </div>
      </section>
    </>
  );
}
function AddInvestmentModal({
  portfolioId,
  onClose,
  onSaved
}:{
  portfolioId:number|null;
  onClose:()=>void;
  onSaved:()=>Promise<void>;
}){
  const [symbol,setSymbol]=useState("");
  const [instrumentType,setInstrumentType]=useState("equity");
  const [quantity,setQuantity]=useState("");
  const [purchasePrice,setPurchasePrice]=useState("");
  const [currency,setCurrency]=useState("USD");
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  async function submit(){
    const parsedQuantity=Number(quantity);
    const parsedPurchasePrice=Number(purchasePrice);
    if(!symbol.trim()||!Number.isFinite(parsedQuantity)||parsedQuantity<=0||!Number.isFinite(parsedPurchasePrice)||parsedPurchasePrice<=0){
      setError("Enter a symbol, quantity, and purchase price greater than zero.");
      return;
    }
    setLoading(true);
    setError("");
    try{
      let selectedPortfolioId=portfolioId;
      if(selectedPortfolioId===null){
        const portfolio=await createPortfolio({
          name:"Long-Term Portfolio",
          base_currency:"INR"
        });
        selectedPortfolioId=portfolio.id;
      }
      await addHolding(selectedPortfolioId,{
        symbol:symbol.trim().toUpperCase(),
        instrument_type:instrumentType,
        quantity:parsedQuantity,
        purchase_price:parsedPurchasePrice,
        currency
      });
      await onSaved();
    }catch(requestError){
      setError(
        requestError instanceof Error
          ?requestError.message
          :"Investment could not be saved."
      );
    }finally{
      setLoading(false);
    }
  }
  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event)=>{
      if(event.currentTarget===event.target){
        onClose();
      }
    }}>
      <section className="modal-panel" role="dialog" aria-modal="true" aria-labelledby="add-investment-title">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">
              PORTFOLIO UPDATE
            </p>
            <h2 id="add-investment-title">
              Add investment
            </h2>
          </div>
          <button className="icon-button" onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>
        <p className="muted">
          Add the purchase details used for portfolio tracking and analysis.
        </p>
        <label>
          Asset symbol
          <input className="form-input" value={symbol} onChange={(event)=>setSymbol(event.target.value)} placeholder="IBM" autoFocus />
        </label>
        <div className="form-two-column">
          <label>
            Asset type
            <select className="form-input" value={instrumentType} onChange={(event)=>setInstrumentType(event.target.value)}>
              <option value="equity">Equity</option>
              <option value="mutual_fund">Mutual fund</option>
              <option value="etf">ETF</option>
            </select>
          </label>
          <label>
            Currency
            <select className="form-input" value={currency} onChange={(event)=>setCurrency(event.target.value)}>
              <option>USD</option>
              <option>INR</option>
              <option>EUR</option>
            </select>
          </label>
        </div>
        <div className="form-two-column">
          <label>
            Quantity
            <input className="form-input" type="number" min="0" step="any" value={quantity} onChange={(event)=>setQuantity(event.target.value)} placeholder="10" />
          </label>
          <label>
            Purchase price
            <input className="form-input" type="number" min="0" step="any" value={purchasePrice} onChange={(event)=>setPurchasePrice(event.target.value)} placeholder="230" />
          </label>
        </div>
        {error&&(
          <p className="error-message" role="alert">
            {error}
          </p>
        )}
        <div className="form-actions">
          <button className="secondary-button" onClick={onClose} disabled={loading}>
            Cancel
          </button>
          <button className="primary-button" onClick={()=>void submit()} disabled={loading}>
            {loading?"Saving...":"Save investment"}
          </button>
        </div>
      </section>
    </div>
  );
}
function App(){
  const [authToken,setAuthToken]=useState<string|null>(
    ()=>getAccessToken()
  );
  const [authUser,setAuthUser]=useState<AuthUser|null>(
    null
  );
  const [authLoading,setAuthLoading]=useState(true);
  const [page,setPage]=useState<Page>("dashboard");
  const [dark,setDark]=useState(()=>{
    if(typeof window==="undefined"){
      return true;
    }
    return localStorage.getItem("riskforge-theme")!=="light";
  });
  const [portfolio,setPortfolio]=useState<PortfolioResponse>();
  const [holdings,setHoldings]=useState<Holding[]>([]);
  const [portfolioError,setPortfolioError]=useState("");
  const [addInvestmentOpen,setAddInvestmentOpen]=useState(false);
  useEffect(()=>{
    if(!authToken){
      setAuthLoading(false);
      return;
    }
    let active=true;
    async function restoreAccount(){
      try{
        const user=await loadCurrentUser();
        const portfolios=await loadPortfolios();
        if(active){
          setAuthUser(user);
          const nextPortfolio=portfolios[0];
          setPortfolio(nextPortfolio);
          const nextHoldings=mapPortfolioHoldings(nextPortfolio);
          setHoldings(await hydrateHoldingQuotes(nextHoldings));
          setPortfolioError("");
        }
      }catch{
        if(active){
          setPortfolioError("We couldn't load your portfolio right now.");
          if(!getAccessToken()){
            setAuthUser(null);
          }
        }
      }finally{
        if(active){
          setAuthLoading(false);
        }
      }
    }
    void restoreAccount();
    return ()=>{
      active=false;
    };
  },[authToken]);
  useEffect(()=>{
    localStorage.setItem(
      "riskforge-theme",
      dark?"dark":"light"
    );
  },[dark]);
  async function refreshPortfolio(){
    const portfolios=await loadPortfolios();
    const nextPortfolio=portfolios[0];
    setPortfolio(nextPortfolio);
    const nextHoldings=mapPortfolioHoldings(nextPortfolio);
    setHoldings(await hydrateHoldingQuotes(nextHoldings));
    setPortfolioError("");
    setAddInvestmentOpen(false);
    setPage("portfolio");
  }
  if(authLoading){
    return (
      <main className="login-page">
        <p className="muted">
          Loading your account...
        </p>
      </main>
    );
  }
  if(!authToken||!authUser){
    return (
      <Login
        onLogin={(user)=>{
          setAuthUser(user);
          setAuthToken(
            getAccessToken()
          );
        }}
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
          <button
            className={page==="dashboard"?"active":""}
            onClick={()=>setPage("dashboard")}
          >
            Dashboard
          </button>
          <button
            className={page==="portfolio"?"active":""}
            onClick={()=>setPage("portfolio")}
          >
            Portfolio
          </button>
          <button
            className={page==="research"?"active":""}
            onClick={()=>setPage("research")}
          >
            Research
          </button>
          <button
            className={page==="analysis"?"active":""}
            onClick={()=>setPage("analysis")}
          >
            Analysis
          </button>
        </nav>
        <div className="top-actions">
          <label
            className="theme-switch"
            title={dark?"Switch to light mode":"Switch to dark mode"}
          >
            <input
              aria-label="Toggle dark mode"
              type="checkbox"
              checked={!dark}
              onChange={()=>setDark(!dark)}
            />
            <span className="theme-icon" aria-hidden="true">
              {dark?"☾":"☀"}
            </span>
            <span className="switch-track">
              <span className="switch-thumb" />
            </span>
            <span className="theme-icon" aria-hidden="true">
              {dark?"☀":"☾"}
            </span>
          </label>
          <button
            className="profile"
            onClick={()=>setPage("profile")}
          >
            {(authUser.display_name||authUser.email)
              .slice(0,2)
              .toUpperCase()}
          </button>
          <button
            className="secondary-button"
            onClick={()=>{
              clearAccessToken();
              setAuthToken(null);
              setAuthUser(null);
            }}
          >
            Sign out
          </button>
        </div>
      </header>
      <main className="content">
        {page==="dashboard"&&(
          <Dashboard
            holdings={holdings}
            onAddInvestment={()=>setAddInvestmentOpen(true)}
          />
        )}
        {page==="portfolio"&&(
          <PortfolioPage
            holdings={holdings}
          />
        )}
        {page==="research"&&(
          <ResearchPage />
        )}
        {page==="analysis"&&(
          <AnalysisPage
            holdings={holdings}
          />
        )}
        {page==="profile"&&(
          <ProfilePage />
        )}
      </main>
      {addInvestmentOpen&&(
        <AddInvestmentModal
          portfolioId={portfolio?.id||null}
          onClose={()=>setAddInvestmentOpen(false)}
          onSaved={refreshPortfolio}
        />
      )}
    </div>
  );
}
export default App;
