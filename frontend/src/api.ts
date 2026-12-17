import { frontendConfig } from "./config";
import {
  InstrumentSearchResult,
  InstrumentQuoteResponse,
  PortfolioForecastRequest,
  PortfolioForecastResponse,
  RegimeResponse,
  AuthTokenResponse,
  AuthUser,
  LoginRequest,
  RegisterRequest,
  PortfolioCreateRequest,
  PortfolioResponse,
  HoldingCreateRequest,
  HoldingResponse
} from "./api-types";
const AUTH_TOKEN_KEY="riskforge-access-token";
export function getAccessToken():string|null{
  return localStorage.getItem(
    AUTH_TOKEN_KEY
  );
}
export function saveAccessToken(
  token:string
):void{
  localStorage.setItem(
    AUTH_TOKEN_KEY,
    token
  );
}
export function clearAccessToken():void{
  localStorage.removeItem(
    AUTH_TOKEN_KEY
  );
}
async function request<T>(
  path:string,
  options:RequestInit={}
):Promise<T>{
  const headers=new Headers(
    options.headers
  );
  headers.set(
    "Content-Type",
    "application/json"
  );
  if(frontendConfig.apiKey){
    headers.set(
      "X-API-Key",
      frontendConfig.apiKey
    );
  }
  const accessToken=getAccessToken();
  if(accessToken){
    headers.set(
      "Authorization",
      `Bearer ${accessToken}`
    );
  }
  const response=await fetch(
    `${frontendConfig.gatewayUrl}${path}`,
    {
      ...options,
      headers
    }
  );
  if(!response.ok){
    const message=await response.text();
    throw new Error(
      `${path} returned ${response.status}: ${message||"request failed"}`
    );
  }
  return response.json() as Promise<T>;
}
export function searchInstruments(
  query:string
):Promise<InstrumentSearchResult[]>{
  const params=new URLSearchParams({
    query
  });
  return request<InstrumentSearchResult[]>(
    `/instruments/search?${params.toString()}`
  );
}
export function loadInstrumentQuote(
  symbol:string
):Promise<InstrumentQuoteResponse>{
  return request<InstrumentQuoteResponse>(
    `/instruments/${encodeURIComponent(symbol)}/quote`
  );
}
export function loadRegime(
  symbol:string,
  start:string,
  end:string
):Promise<RegimeResponse>{
  const params=new URLSearchParams({
    start,
    end
  });
  return request<RegimeResponse>(
    `/instruments/${encodeURIComponent(symbol)}/regime?${params.toString()}`
  );
}
export function loadForecast(
  requestBody:PortfolioForecastRequest
):Promise<PortfolioForecastResponse>{
  return request<PortfolioForecastResponse>(
    "/portfolio/forecast",
    {
      method:"POST",
      body:JSON.stringify(
        requestBody
      )
    }
  );
}
export function loadAssetForecast(
  symbol:string,
  start:string,
  end:string
):Promise<PortfolioForecastResponse>{
  const params=new URLSearchParams({
    start,
    end,
    horizon:"10",
    path_count:"1000",
    seed:"42"
  });
  return request<PortfolioForecastResponse>(
    `/instruments/${encodeURIComponent(symbol)}/forecast?${params.toString()}`
  );
}
export function loadGatewayHealth():Promise<{
  status:string
}>{
  return request<{
    status:string
  }>("/health");
}
export function registerUser(
  requestBody:RegisterRequest
):Promise<AuthTokenResponse>{
  return request<AuthTokenResponse>(
    "/auth/register",
    {
      method:"POST",
      body:JSON.stringify(requestBody)
    }
  );
}
export function loginUser(
  requestBody:LoginRequest
):Promise<AuthTokenResponse>{
  return request<AuthTokenResponse>(
    "/auth/login",
    {
      method:"POST",
      body:JSON.stringify(requestBody)
    }
  );
}
export function loadCurrentUser():Promise<AuthUser>{
  return request<AuthUser>(
    "/auth/me"
  );
}
export function loadPortfolios():Promise<PortfolioResponse[]>{
  return request<PortfolioResponse[]>(
    "/portfolios"
  );
}
export function createPortfolio(
  requestBody:PortfolioCreateRequest
):Promise<PortfolioResponse>{
  return request<PortfolioResponse>(
    "/portfolios",
    {
      method:"POST",
      body:JSON.stringify(requestBody)
    }
  );
}
export function addHolding(
  portfolioId:number,
  requestBody:HoldingCreateRequest
):Promise<HoldingResponse>{
  return request<HoldingResponse>(
    `/portfolios/${portfolioId}/holdings`,
    {
      method:"POST",
      body:JSON.stringify(requestBody)
    }
  );
}
