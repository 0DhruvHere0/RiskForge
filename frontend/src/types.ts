export type Regime="CALM"|"NORMAL"|"STRESSED";
export type Page="dashboard"|"portfolio"|"research"|"analysis"|"profile";
export type AssetType="Equity"|"Mutual Fund";
export interface Holding {
  symbol:string;
  name:string;
  type:AssetType;
  value:string;
  returnValue:string;
  regime:Regime;
  quantity:number;
  purchasePrice:string;
  currentPrice:string;
  purchasePriceValue:number;
  currentPriceValue:number;
  currency:string;
  valueAmount:number;
  returnPercent:number;
  drift:number;
  volatility:number;
  historyStart:string;
  historyEnd:string;
}
export interface MetricData {
  label:string;
  value:string;
  detail:string;
  positive?:boolean;
}
