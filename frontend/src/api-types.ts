export interface InstrumentSearchResult {
  symbol:string;
  name:string;
  instrument_type:string;
  exchange:string;
  currency:string;
  source:string;
}
export interface InstrumentQuoteResponse {
  symbol:string;
  provider_symbol:string;
  price:number;
  currency:string;
  exchange:string;
  source:string;
  as_of:string;
}
export interface RegimeFeatures {
  annualized_return:number;
  annualized_volatility:number;
  maximum_drawdown:number;
  momentum:number;
  observation_count:number;
}
export interface RegimeResponse {
  symbol:string;
  regime:"calm"|"normal"|"stressed";
  confidence:number;
  features:RegimeFeatures;
  drivers:string[];
}
export interface ForecastHoldingRequest {
  symbol:string;
  quantity:number;
  purchase_price:number;
  current_price:number;
  drift:number;
  volatility:number;
}
export interface PortfolioForecastRequest {
  holdings:ForecastHoldingRequest[];
  start:string;
  end:string;
  horizon:number;
  path_count:number;
  seed:number;
}
export interface PortfolioForecastResponse {
  expected_value:number;
  lower_value:number;
  median_value:number;
  upper_value:number;
  sample_paths:number[][];
  historical_dates:string[];
  historical_values:number[];
}
export interface AuthTokenResponse {
  access_token:string;
  token_type:string;
  expires_in:number;
}
export interface AuthUser {
  id:number;
  email:string;
  display_name:string|null;
}
export interface RegisterRequest {
  email:string;
  password:string;
  display_name?:string;
}
export interface LoginRequest {
  email:string;
  password:string;
}
export interface PortfolioCreateRequest {
  name:string;
  base_currency:string;
}
export interface HoldingCreateRequest {
  symbol:string;
  instrument_type:string;
  quantity:number;
  purchase_price:number;
  currency:string;
}
export interface HoldingResponse {
  id:number;
  symbol:string;
  instrument_type:string;
  quantity:string;
  purchase_price:string;
  currency:string;
}
export interface PortfolioResponse {
  id:number;
  name:string;
  base_currency:string;
  holdings:HoldingResponse[];
}
