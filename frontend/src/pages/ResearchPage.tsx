import { useEffect, useRef, useState } from "react";
import { loadAssetForecast, loadRegime, searchInstruments } from "../api";
import { InstrumentSearchResult, PortfolioForecastResponse, RegimeResponse } from "../api-types";
import ForecastChart from "../components/ForecastChart";
function money(value:number,currency:string){
  return `${currency} ${Math.round(value).toLocaleString("en-IN")}`;
}
function ResearchPage(){
  const [query,setQuery]=useState("");
  const [results,setResults]=useState<InstrumentSearchResult[]>([]);
  const [selected,setSelected]=useState<InstrumentSearchResult>();
  const [forecast,setForecast]=useState<PortfolioForecastResponse>();
  const [regime,setRegime]=useState<RegimeResponse>();
  const [loading,setLoading]=useState(false);
  const [searching,setSearching]=useState(false);
  const [error,setError]=useState("");
  const analysisRef=useRef<HTMLElement>(null);
  const searchSequence=useRef(0);
  async function search(searchTerm=query){
    if(!searchTerm.trim()){
      setResults([]);
      setSelected(undefined);
      setForecast(undefined);
      setRegime(undefined);
      return;
    }
    const sequence=++searchSequence.current;
    setSearching(true);
    setError("");
    try{
      const response=await searchInstruments(searchTerm.trim());
      if(sequence!==searchSequence.current){
        return;
      }
      const normalized=searchTerm.trim().toUpperCase();
      const matching=response.filter((instrument)=>
        instrument.symbol.toUpperCase().startsWith(normalized)
        ||instrument.name.toUpperCase().includes(normalized)
      );
      const nextResults=matching.slice(0,5);
      setResults(nextResults);
      if(nextResults.length===0){
        setError("No supported assets found");
      }
    }catch(requestError){
      if(sequence===searchSequence.current){
        setError(
          requestError instanceof Error
            ?requestError.message
            :"instrument search failed"
        );
      }
    }finally{
      if(sequence===searchSequence.current){
        setSearching(false);
      }
    }
  }
  useEffect(()=>{
    if(!selected){
      setForecast(undefined);
      setRegime(undefined);
      return;
    }
    let active=true;
    const asset=selected;
    setForecast(undefined);
    setRegime(undefined);
    async function loadAnalysis(){
      setLoading(true);
      setError("");
      try{
        const start="2026-11-01";
        const end="2026-11-30";
        const [forecastResult,regimeResult]=await Promise.all([
          loadAssetForecast(asset.symbol,start,end),
          loadRegime(asset.symbol,start,end)
        ]);
        if(active){
          setForecast(forecastResult);
          setRegime(regimeResult);
        }
      }catch(requestError){
        if(active){
          setForecast(undefined);
          setRegime(undefined);
          const message=requestError instanceof Error
            ?requestError.message
            :"asset analysis failed";
          setError(message.includes("returned 502")
            ?"Historical data is not available for this asset on the configured providers"
            :message);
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
  },[selected]);
  useEffect(()=>{
    if(selected&&forecast){
      analysisRef.current?.scrollIntoView({
        behavior:"smooth",
        block:"start"
      });
    }
  },[selected,forecast]);
  return (
    <>
      <section className="page-heading">
        <div>
          <p className="eyebrow">
            ASSET RESEARCH
          </p>
          <h1>
            Explore any investment
          </h1>
          <p className="muted">
            Analyze assets you do not currently own using market history, forecasts, and regime signals.
          </p>
        </div>
        <span className="status normal">
          {loading?"ANALYZING":"MARKET DATA"}
        </span>
      </section>
      <section className="panel research-search-panel">
        <div className="research-search">
          <input
            className="search-input"
            value={query}
            onChange={(event)=>setQuery(event.target.value)}
            onKeyDown={(event)=>{
              if(event.key==="Enter"){
                void search(query);
              }
            }}
            placeholder="Search IBM, HDFC, or an asset symbol"
          />
          <button
            className="primary-button"
            onClick={()=>void search(query)}
            disabled={searching}
          >
            {searching?"Searching":"Search asset"}
          </button>
        </div>
        {results.length>0&&(
          <div className="search-results">
            {results.map((instrument)=>(
              <button
                className={selected?.symbol===instrument.symbol?"search-result selected":"search-result"}
                key={`${instrument.source}-${instrument.symbol}`}
                onClick={()=>{
                  setSelected(instrument);
                  setQuery(instrument.symbol);
                  setResults([]);
                }}
              >
                <span>
                  <strong>
                    {instrument.symbol}
                  </strong>
                  <small>
                    {instrument.name}
                  </small>
                </span>
                <span className="muted">
                  {instrument.instrument_type}
                </span>
              </button>
            ))}
          </div>
        )}
        {error&&(
          <p className="error-message">
            {error}
          </p>
        )}
      </section>
      {selected&&(
        <>
          <section className="research-asset-heading">
            <div>
              <p className="eyebrow">
                SELECTED ASSET
              </p>
              <h2>
                {selected.name}
              </h2>
              <p className="muted">
                {selected.symbol} · {selected.exchange} · {selected.instrument_type}
              </p>
            </div>
            <span className="status normal">
              LIVE MARKET DATA
            </span>
          </section>
          <section className="analysis-metrics">
            <div className="panel">
              <span className="muted">
                Latest observed value
              </span>
              <strong>
                {forecast?money(forecast.historical_values[forecast.historical_values.length-1]||0,selected.currency):"—"}
              </strong>
            </div>
            <div className="panel">
              <span className="muted">
                10-year median forecast
              </span>
              <strong>
                {forecast?money(forecast.median_value,selected.currency):"—"}
              </strong>
            </div>
            <div className="panel">
              <span className="muted">
                Forecast range
              </span>
              <strong>
                {forecast?`${money(forecast.lower_value,selected.currency)} – ${money(forecast.upper_value,selected.currency)}`:"—"}
              </strong>
            </div>
            <div className="panel">
              <span className="muted">
                Current regime
              </span>
              <strong className="positive">
                {regime?.regime.toUpperCase()||"—"}
              </strong>
            </div>
          </section>
          <section
            className="analysis-grid research-analysis"
            ref={analysisRef}
          >
            <div className="panel">
              <div className="panel-heading">
                <div>
                  <h2>
                    Historical price and forecast
                  </h2>
                  <p className="muted">
                    Actual provider history connected to a 10-year simulation
                  </p>
                </div>
                <span className="status normal">
                  {forecast?`${Math.min(forecast.sample_paths.length,48)} SAMPLE PATHS`:"LOADING"}
                </span>
              </div>
              <ForecastChart
                lower={forecast?.lower_value}
                upper={forecast?.upper_value}
                paths={forecast?.sample_paths}
                historicalValues={forecast?.historical_values}
                currency={selected.currency}
              />
            </div>
            <div className="panel">
              <h2>
                Regime explanation
              </h2>
              <div className="analysis-regime">
                <span className="status normal">
                  {regime?.regime.toUpperCase()||"—"}
                </span>
                <strong>
                  {regime?`${Math.round(regime.confidence*100)}%`:"—"}
                </strong>
              </div>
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
        </>
      )}
    </>
  );
}
export default ResearchPage;
