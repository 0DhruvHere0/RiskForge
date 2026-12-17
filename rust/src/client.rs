use crate::errors::ErrorResponse;
use crate::models::InstrumentSearchResult;
use crate::models::PortfolioForecastRequest;
use crate::models::PortfolioForecastResponse;
use crate::models::RegimeResponse;
use reqwest::Client;
use serde::de::DeserializeOwned;
use serde::Deserialize;
#[derive(Clone)]
pub struct AnalyticsClient {
    client: Client,
    base_url: String,
    api_key: Option<String>,
}
#[derive(Debug)]
pub enum AnalyticsClientError {
    Transport(reqwest::Error),
    Upstream {
        status: u16,
        body: Option<ErrorResponse>,
        detail: Option<String>,
    },
    Decode(reqwest::Error),
}
impl AnalyticsClientError {
    pub fn status_code(&self) -> Option<u16> {
        match self {
            Self::Upstream { status, .. } => Some(*status),
            _ => None,
        }
    }
}
#[derive(Debug, Deserialize)]
struct DetailResponse {
    detail: Option<String>,
}
impl AnalyticsClient {
    pub fn new(base_url: impl Into<String>, api_key: Option<String>) -> Self {
        Self {
            client: Client::new(),
            base_url: base_url.into().trim_end_matches('/').to_string(),
            api_key,
        }
    }
    pub fn endpoint(&self) -> String {
        format!("{}/portfolio/forecast", self.base_url)
    }
    fn with_api_key(&self, builder: reqwest::RequestBuilder) -> reqwest::RequestBuilder {
        match &self.api_key {
            Some(api_key) => builder.header("X-API-Key", api_key),
            None => builder,
        }
    }
    async fn send_json<T>(request: reqwest::RequestBuilder) -> Result<T, AnalyticsClientError>
    where
        T: DeserializeOwned,
    {
        let response = request
            .send()
            .await
            .map_err(AnalyticsClientError::Transport)?;
        let status = response.status();
        if !status.is_success() {
            let bytes = response
                .bytes()
                .await
                .map_err(AnalyticsClientError::Transport)?;
            let body = serde_json::from_slice::<ErrorResponse>(&bytes).ok();
            let detail = serde_json::from_slice::<DetailResponse>(&bytes)
                .ok()
                .and_then(|value| value.detail);
            return Err(AnalyticsClientError::Upstream {
                status: status.as_u16(),
                body,
                detail,
            });
        }
        response
            .json::<T>()
            .await
            .map_err(AnalyticsClientError::Decode)
    }
    pub async fn forecast(
        &self,
        request: &PortfolioForecastRequest,
    ) -> Result<PortfolioForecastResponse, AnalyticsClientError> {
        let builder = self.client.post(self.endpoint());
        Self::send_json(self.with_api_key(builder).json(request)).await
    }
    pub async fn asset_forecast(
        &self,
        symbol: &str,
        start: &str,
        end: &str,
        horizon: f64,
        path_count: usize,
        seed: u64,
    ) -> Result<PortfolioForecastResponse, AnalyticsClientError> {
        let builder = self
            .client
            .get(format!("{}/instruments/{}/forecast", self.base_url, symbol));
        Self::send_json(self.with_api_key(builder).query(&[
            ("start", start.to_string()),
            ("end", end.to_string()),
            ("horizon", horizon.to_string()),
            ("path_count", path_count.to_string()),
            ("seed", seed.to_string()),
        ]))
        .await
    }
    pub async fn search(
        &self,
        query: &str,
    ) -> Result<Vec<InstrumentSearchResult>, AnalyticsClientError> {
        let builder = self
            .client
            .get(format!("{}/instruments/search", self.base_url));
        Self::send_json(self.with_api_key(builder).query(&[("query", query)])).await
    }
    pub async fn quote(
        &self,
        symbol: &str,
    ) -> Result<crate::models::InstrumentQuoteResponse, AnalyticsClientError> {
        let builder = self
            .client
            .get(format!("{}/instruments/{}/quote", self.base_url, symbol));
        Self::send_json(self.with_api_key(builder)).await
    }
    pub async fn regime(
        &self,
        symbol: &str,
        start: &str,
        end: &str,
    ) -> Result<RegimeResponse, AnalyticsClientError> {
        let builder = self
            .client
            .get(format!("{}/instruments/{}/regime", self.base_url, symbol));
        Self::send_json(
            self.with_api_key(builder)
                .query(&[("start", start), ("end", end)]),
        )
        .await
    }
    pub async fn health(&self) -> Result<crate::HealthResponse, AnalyticsClientError> {
        let builder = self.client.get(format!("{}/health", self.base_url));
        Self::send_json(self.with_api_key(builder)).await
    }
    fn with_bearer(
        &self,
        builder: reqwest::RequestBuilder,
        token: &str,
    ) -> reqwest::RequestBuilder {
        builder.header("Authorization", format!("Bearer {}", token))
    }
    pub async fn register(
        &self,
        request: &crate::models::RegisterRequest,
    ) -> Result<crate::models::TokenResponse, AnalyticsClientError> {
        let builder = self.client.post(format!("{}/auth/register", self.base_url));
        Self::send_json(self.with_api_key(builder).json(request)).await
    }
    pub async fn login(
        &self,
        request: &crate::models::LoginRequest,
    ) -> Result<crate::models::TokenResponse, AnalyticsClientError> {
        let builder = self.client.post(format!("{}/auth/login", self.base_url));
        Self::send_json(self.with_api_key(builder).json(request)).await
    }
    pub async fn me(
        &self,
        token: &str,
    ) -> Result<crate::models::UserResponse, AnalyticsClientError> {
        let builder = self.client.get(format!("{}/auth/me", self.base_url));
        Self::send_json(self.with_bearer(builder, token)).await
    }
    pub async fn list_portfolios(
        &self,
        token: &str,
    ) -> Result<Vec<crate::models::PortfolioResponse>, AnalyticsClientError> {
        let builder = self.client.get(format!("{}/portfolios", self.base_url));
        Self::send_json(self.with_bearer(builder, token)).await
    }
    pub async fn create_portfolio(
        &self,
        token: &str,
        request: &crate::models::PortfolioCreateRequest,
    ) -> Result<crate::models::PortfolioResponse, AnalyticsClientError> {
        let builder = self.client.post(format!("{}/portfolios", self.base_url));
        Self::send_json(self.with_bearer(builder, token).json(request)).await
    }
    pub async fn add_holding(
        &self,
        token: &str,
        portfolio_id: i64,
        request: &crate::models::HoldingCreateRequest,
    ) -> Result<crate::models::HoldingResponse, AnalyticsClientError> {
        let builder = self.client.post(format!(
            "{}/portfolios/{}/holdings",
            self.base_url, portfolio_id
        ));
        Self::send_json(self.with_bearer(builder, token).json(request)).await
    }
}
