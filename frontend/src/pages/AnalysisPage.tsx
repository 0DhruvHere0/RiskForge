import { useEffect, useState } from "react";
import { loadForecast, loadRegime } from "../api";
import { PortfolioForecastResponse, RegimeResponse } from "../api-types";
import ForecastChart from "../components/ForecastChart";
import { Holding } from "../types";
interface AnalysisPageProps {
  holdings:Holding[];
}
function money(value:number,currency="INR"){
  if(currency==="INR"){
    return `₹${Math.round(value).toLocaleString("en-IN")}`;
  }
  return `${currency} ${Math.round(value).toLocaleString("en-US")}`;
}
function AnalysisPage({
  holdings
}:AnalysisPageProps){
  const [forecast,setForecast]=useState<PortfolioForecastResponse>();
  const [regime,setRegime]=useState<RegimeResponse>();
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [selectedSymbol,setSelectedSymbol]=useState("portfolio");
  const analysisHoldings=selectedSymbol==="portfolio"
    ?holdings
    :holdings.filter(
      (holding)=>holding.symbol===selectedSymbol
    );
  useEffect(()=>{
    if(analysisHoldings.length===0){
      setForecast(undefined);
      setRegime(undefined);
      return;
    }
    let active=true;
    const firstHolding=analysisHoldings[0];
    async function loadAnalysis(){
      setLoading(true);
      setError("");
      try{
        const forecastRequest={
          holdings:analysisHoldings.map((holding)=>({
            symbol:holding.symbol,
            quantity:holding.quantity,
            purchase_price:holding.purchasePriceValue,
            current_price:holding.currentPriceValue,
            drift:holding.drift,
            volatility:holding.volatility
          })),
          start:firstHolding.historyStart,
          end:firstHolding.historyEnd,
          horizon:10,
          path_count:1000,
          seed:42
        };
        let forecastResult:
          |{status:"fulfilled";value:PortfolioForecastResponse}
          |{status:"rejected";reason:unknown};
        let regimeResult:
          |{status:"fulfilled";value:RegimeResponse}
          |{status:"rejected";reason:unknown};
        try{
          forecastResult={
            status:"fulfilled",
            value:await loadForecast(forecastRequest)
          };
        }catch(reason){
          forecastResult={
            status:"rejected",
            reason
          };
        }
        try{
          regimeResult={
            status:"fulfilled",
            value:await loadRegime(
              firstHolding.symbol,
              firstHolding.historyStart,
              firstHolding.historyEnd
            )
          };
        }catch(reason){
          regimeResult={
            status:"rejected",
            reason
          };
        }
        if(!active){
          return;
        }
        const errors:string[]=[];
        if(forecastResult.status==="fulfilled"){
          setForecast(forecastResult.value);
        }else{
          errors.push(
            forecastResult.reason instanceof Error
              ?`Forecast: ${forecastResult.reason.message}`
              :"Forecast request failed"
          );
        }
        if(regimeResult.status==="fulfilled"){
          setRegime(regimeResult.value);
        }else{
          errors.push(
            regimeResult.reason instanceof Error
              ?`Regime: ${regimeResult.reason.message}`
              :"Regime request failed"
          );
        }
        setError(errors.join(" | "));
      }catch(requestError){
        if(active){
          setError(
            requestError instanceof Error
              ?requestError.message
              :"analysis request failed"
          );
        }
      }finally{
        if(active){
          setLoading(false);
        }
      }
    }
    void loadAnalysis();
    return ()=>{
      active=false;
    };
  },[holdings,selectedSymbol]);
  const regimeLabel=regime?.regime.toUpperCase()||"—";
  const confidence=regime
    ?`${Math.round(regime.confidence*100)}%`
    :"—";
  const displayCurrency=holdings.length>0?holdings[0].currency:"INR";
  return (
    <>
      <section className="page-heading">
        <div>
          <p className="eyebrow">
            QUANTITATIVE ANALYSIS
          </p>
          <h1>
            Portfolio analysis
          </h1>
          <p className="muted">
            Live forecast and regime analysis from the RiskForge services
          </p>
        </div>
        <select
          value={selectedSymbol}
          onChange={(event)=>setSelectedSymbol(event.target.value)}
        >
          <option value="portfolio">
            My portfolio
          </option>
          {holdings.map((holding)=>(
            <option
              value={holding.symbol}
              key={holding.symbol}
            >
              {holding.symbol}
            </option>
          ))}
        </select>
        <span className="status normal">
          {loading?"UPDATING":"LIVE"}
        </span>
      </section>
      {error&&(
        <p className="error-message">
          {error}
        </p>
      )}
      <section className="analysis-metrics">
        <div className="panel">
          <span className="muted">
            Median forecast
          </span>
          <strong>
            {forecast?money(forecast.median_value,displayCurrency):"—"}
          </strong>
        </div>
        <div className="panel">
          <span className="muted">
            Lower estimate
          </span>
          <strong className="negative">
            {forecast?money(forecast.lower_value,displayCurrency):"—"}
          </strong>
        </div>
        <div className="panel">
          <span className="muted">
            Expected value
          </span>
          <strong>
            {forecast?money(forecast.expected_value,displayCurrency):"—"}
          </strong>
        </div>
        <div className="panel">
          <span className="muted">
            Upper estimate
          </span>
          <strong className="positive">
            {forecast?money(forecast.upper_value,displayCurrency):"—"}
          </strong>
        </div>
      </section>
      <section className="analysis-grid">
        <div className="panel">
          <div className="panel-heading">
            <div>
              <h2>
                Forecast distribution
              </h2>
              <p className="muted">
                10-year Monte Carlo projection
              </p>
            </div>
            <span className="status normal">
              {forecast
                ?`${Math.min(forecast.sample_paths.length,48)} SAMPLE PATHS`
                :"1,000 RUNS"}
            </span>
          </div>
          <ForecastChart
            median={forecast?.median_value}
            lower={forecast?.lower_value}
            upper={forecast?.upper_value}
            paths={forecast?.sample_paths}
            historicalValues={forecast?.historical_values}
            currency={displayCurrency}
          />
        </div>
        <div className="panel">
          <h2>
            Regime explanation
          </h2>
          <div className="analysis-regime">
            <span className="status normal">
              {regimeLabel}
            </span>
            <strong>
              {confidence}
            </strong>
          </div>
          <ul className="driver-list">
            {(regime?.drivers||[
              "Waiting for market features",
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
      <section className="panel">
        <div className="panel-heading">
          <h2>
            Forecast range
          </h2>
          <span className="muted">
            Estimated portfolio outcomes
          </span>
        </div>
        <div className="stress-row">
          <span>
            Lower estimate
          </span>
          <strong className="negative">
            {forecast?money(forecast.lower_value,displayCurrency):"—"}
          </strong>
        </div>
        <div className="stress-row">
          <span>
            Median estimate
          </span>
          <strong>
            {forecast?money(forecast.median_value,displayCurrency):"—"}
          </strong>
        </div>
        <div className="stress-row">
          <span>
            Upper estimate
          </span>
          <strong className="positive">
            {forecast?money(forecast.upper_value,displayCurrency):"—"}
          </strong>
        </div>
      </section>
    </>
  );
}
export default AnalysisPage;
