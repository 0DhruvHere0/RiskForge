import { useEffect, useState } from "react";
import { loadForecast } from "../api";
import { PortfolioForecastResponse } from "../api-types";
import HoldingsTable from "../components/HoldingsTable";
import Metric from "../components/Metric";
import { Holding } from "../types";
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
function exportHoldings(holdings:Holding[]){
  const rows=[
    ["Symbol","Name","Type","Quantity","Purchase Price","Current Price","Value","Return"],
    ...holdings.map((holding)=>[
      holding.symbol,
      holding.name,
      holding.type,
      String(holding.quantity),
      String(holding.purchasePriceValue),
      String(holding.currentPriceValue),
      String(holding.valueAmount),
      `${holding.returnPercent.toFixed(2)}%`
    ])
  ];
  const csv=rows.map((row)=>row.map((value)=>`"${value.replace(/"/g,'""')}"`).join(",")).join("\n");
  const blob=new Blob([csv],{type:"text/csv;charset=utf-8"});
  const url=URL.createObjectURL(blob);
  const link=document.createElement("a");
  link.href=url;
  link.download="riskforge-portfolio.csv";
  link.click();
  URL.revokeObjectURL(url);
}
function PortfolioPage({
  holdings
}:{
  holdings:Holding[];
}){
  const [forecast,setForecast]=useState<PortfolioForecastResponse>();
  useEffect(()=>{
    if(holdings.length===0){
      return;
    }
    let active=true;
    const firstHolding=holdings[0];
    void loadForecast({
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
      horizon:10,
      path_count:1000,
      seed:42
    }).then((result)=>{
      if(active){
        setForecast(result);
      }
    }).catch(()=>{
      if(active){
        setForecast(undefined);
      }
    });
    return ()=>{
      active=false;
    };
  },[holdings]);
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
  return (
    <>
      <section className="page-heading">
        <div>
          <p className="eyebrow">
            PORTFOLIO MANAGEMENT
          </p>
          <h1>
            My Portfolio
          </h1>
          <p className="muted">
            Manage your investments, allocations, and returns
          </p>
        </div>
      </section>
      <section className="metric-grid">
        <Metric
          label="Current value"
          value={displayCurrency==="MIXED"?"Mixed currencies":money(currentValue,displayCurrency)}
          detail={`+${returnPercent.toFixed(1)}% all time`}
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
          label="10-year median forecast"
          value={forecast?money(forecast.median_value,displayCurrency):"—"}
          detail="1,000 simulations · 48 shown"
        />
      </section>
      <section className="panel">
        <div className="panel-heading">
          <div>
            <h2>
              Portfolio holdings
            </h2>
            <p className="muted">
              Stocks and mutual funds currently tracked
            </p>
          </div>
          <button
            className="secondary-button"
            onClick={()=>exportHoldings(holdings)}
          >
            Export
          </button>
        </div>
        <HoldingsTable
          holdings={holdings}
        />
      </section>
    </>
  );
}
export default PortfolioPage;
