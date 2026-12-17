use serde::{Deserialize, Serialize};
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct PortfolioHolding {
    pub symbol: String,
    pub quantity: f64,
    pub purchase_price: f64,
    pub current_price: f64,
    pub drift: f64,
    pub volatility: f64,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct PortfolioForecastRequest {
    pub holdings: Vec<PortfolioHolding>,
    pub start: String,
    pub end: String,
    pub horizon: f64,
    pub path_count: usize,
    pub seed: u64,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct PortfolioForecastResponse {
    pub expected_value: f64,
    pub lower_value: f64,
    pub median_value: f64,
    pub upper_value: f64,
    pub sample_paths: Vec<Vec<f64>>,
    pub historical_dates: Vec<String>,
    pub historical_values: Vec<f64>,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct InstrumentSearchResult {
    pub symbol: String,
    pub name: String,
    pub instrument_type: String,
    pub exchange: String,
    pub currency: String,
    pub source: String,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct InstrumentQuoteResponse {
    pub symbol: String,
    pub provider_symbol: String,
    pub price: f64,
    pub currency: String,
    pub exchange: String,
    pub source: String,
    pub as_of: String,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct RegimeFeatures {
    pub annualized_return: f64,
    pub annualized_volatility: f64,
    pub maximum_drawdown: f64,
    pub momentum: f64,
    pub observation_count: usize,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct RegimeResponse {
    pub symbol: String,
    pub regime: String,
    pub confidence: f64,
    pub features: RegimeFeatures,
    pub drivers: Vec<String>,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct RegisterRequest {
    pub email: String,
    pub password: String,
    pub display_name: Option<String>,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct LoginRequest {
    pub email: String,
    pub password: String,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct TokenResponse {
    pub access_token: String,
    pub token_type: String,
    pub expires_in: u64,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct UserResponse {
    pub id: i64,
    pub email: String,
    pub display_name: Option<String>,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct PortfolioCreateRequest {
    pub name: String,
    pub base_currency: String,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct HoldingCreateRequest {
    pub symbol: String,
    pub instrument_type: String,
    pub quantity: f64,
    pub purchase_price: f64,
    pub currency: String,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct HoldingResponse {
    pub id: i64,
    pub symbol: String,
    pub instrument_type: String,
    pub quantity: String,
    pub purchase_price: String,
    pub currency: String,
}
#[derive(Debug, Deserialize, Serialize, PartialEq)]
pub struct PortfolioResponse {
    pub id: i64,
    pub name: String,
    pub base_currency: String,
    pub holdings: Vec<HoldingResponse>,
}
