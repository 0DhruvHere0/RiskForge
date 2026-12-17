import { Holding } from "./types";
export const holdings:Holding[]=[
  {
    symbol:"IBM",
    name:"International Business Machines",
    type:"Equity",
    value:"₹49,616",
    returnValue:"+8.0%",
    regime:"CALM",
    quantity:200,
    purchasePrice:"₹46,000",
    currentPrice:"₹49,616",
    purchasePriceValue:230,
    currentPriceValue:248.08,
    currency:"USD",
    valueAmount:49616,
    returnPercent:8,
    drift:0.05,
    volatility:0.2,
    historyStart:"2026-11-01",
    historyEnd:"2026-11-30"
  },
  {
    symbol:"128628",
    name:"HDFC Banking & PSU Fund",
    type:"Mutual Fund",
    value:"₹74,898",
    returnValue:"+15.3%",
    regime:"NORMAL",
    quantity:3068,
    purchasePrice:"₹64,919",
    currentPrice:"₹74,898",
    purchasePriceValue:21.16,
    currentPriceValue:24.4125,
    currency:"INR",
    valueAmount:74898,
    returnPercent:15.3,
    drift:0.05,
    volatility:0.1,
    historyStart:"2026-11-01",
    historyEnd:"2026-11-30"
  }
];
export const portfolioMetrics=[
  {
    label:"Current value",
    value:"₹1,24,514",
    detail:"+12.4% all time",
    positive:true
  },
  {
    label:"Invested value",
    value:"₹1,10,919",
    detail:"2 holdings"
  },
  {
    label:"Total return",
    value:"+₹13,595",
    detail:"+12.4%",
    positive:true
  },
  {
    label:"10-year median forecast",
    value:"₹2,18,300",
    detail:"10,000 paths"
  }
];
