import { frontendConfig } from "./config";
import {
  InstrumentSearchResult,
  PortfolioForecastRequest,
  PortfolioForecastResponse,
  RegimeResponse
} from "./api-types";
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
