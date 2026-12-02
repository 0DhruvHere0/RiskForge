use crate::models::InstrumentSearchResult;
use crate::models::PortfolioForecastRequest;
use crate::models::PortfolioForecastResponse;
use crate::models::RegimeResponse;
use reqwest::Client;
#[derive(Clone)]
pub struct AnalyticsClient {
    client: Client,
    base_url: String,
    api_key: Option<String>,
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
    pub async fn forecast(
        &self,
        request: &PortfolioForecastRequest,
    ) -> Result<PortfolioForecastResponse, reqwest::Error> {
        let builder = self.client.post(self.endpoint());
        self.with_api_key(builder)
            .json(request)
            .send()
            .await?
            .error_for_status()?
            .json::<PortfolioForecastResponse>()
            .await
    }
    pub async fn asset_forecast(
        &self,
        symbol: &str,
        start: &str,
        end: &str,
        horizon: f64,
        path_count: usize,
        seed: u64,
    ) -> Result<PortfolioForecastResponse, reqwest::Error> {
        let builder = self
            .client
            .get(format!("{}/instruments/{}/forecast", self.base_url, symbol));
        self.with_api_key(builder)
            .query(&[
                ("start", start.to_string()),
                ("end", end.to_string()),
                ("horizon", horizon.to_string()),
                ("path_count", path_count.to_string()),
                ("seed", seed.to_string()),
            ])
            .send()
            .await?
            .error_for_status()?
            .json::<PortfolioForecastResponse>()
            .await
    }
    pub async fn search(&self, query: &str) -> Result<Vec<InstrumentSearchResult>, reqwest::Error> {
        let builder = self
            .client
            .get(format!("{}/instruments/search", self.base_url));
        self.with_api_key(builder)
            .query(&[("query", query)])
            .send()
            .await?
            .error_for_status()?
            .json::<Vec<InstrumentSearchResult>>()
            .await
    }
    pub async fn regime(
        &self,
        symbol: &str,
        start: &str,
        end: &str,
    ) -> Result<RegimeResponse, reqwest::Error> {
        let builder = self
            .client
            .get(format!("{}/instruments/{}/regime", self.base_url, symbol));
        self.with_api_key(builder)
            .query(&[("start", start), ("end", end)])
            .send()
            .await?
            .error_for_status()?
            .json::<RegimeResponse>()
            .await
    }
    pub async fn health(&self) -> Result<crate::HealthResponse, reqwest::Error> {
        let builder = self.client.get(format!("{}/health", self.base_url));
        self.with_api_key(builder)
            .send()
            .await?
            .error_for_status()?
            .json::<crate::HealthResponse>()
            .await
    }
}
