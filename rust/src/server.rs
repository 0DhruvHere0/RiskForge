use crate::client::AnalyticsClient;
use crate::errors::ErrorResponse;
use crate::health_response;
use crate::models::InstrumentSearchResult;
use crate::models::LoginRequest;
use crate::models::PortfolioForecastRequest;
use crate::models::PortfolioForecastResponse;
use crate::models::RegimeResponse;
use crate::models::RegisterRequest;
use crate::models::TokenResponse;
use crate::models::UserResponse;
use crate::validation::validate_forecast_request;
use crate::HealthResponse;
use axum::extract::Path;
use axum::extract::Query;
use axum::extract::State;
use axum::http::header::AUTHORIZATION;
use axum::http::HeaderMap;
use axum::http::StatusCode;
use axum::routing::get;
use axum::routing::post;
use axum::Json;
use axum::Router;
use serde::Deserialize;
use std::sync::Arc;
use tower_http::cors::CorsLayer;
use tower_http::trace::TraceLayer;
#[derive(Debug, Deserialize)]
struct SearchQuery {
    query: String,
}
#[derive(Debug, Deserialize)]
struct RegimeQuery {
    start: String,
    end: String,
}
#[derive(Debug, Deserialize)]
struct AssetForecastQuery {
    start: String,
    end: String,
    horizon: f64,
    path_count: usize,
    seed: u64,
}
fn map_analytics_error(
    error: crate::client::AnalyticsClientError,
) -> (StatusCode, Json<ErrorResponse>) {
    match error {
        crate::client::AnalyticsClientError::Upstream {
            status,
            body,
            detail,
        } => {
            let status_code = StatusCode::from_u16(status).unwrap_or(StatusCode::BAD_GATEWAY);
            let response = body.unwrap_or_else(|| {
                if let Some(message) = detail {
                    ErrorResponse::bad_request(message)
                } else if status_code.is_client_error() {
                    ErrorResponse::bad_request("analytics request rejected")
                } else {
                    ErrorResponse::bad_gateway("analytics service unavailable")
                }
            });
            (status_code, Json(response))
        }
        _ => (
            StatusCode::BAD_GATEWAY,
            Json(ErrorResponse::bad_gateway("analytics service unavailable")),
        ),
    }
}
pub fn router() -> Router {
    Router::new()
        .route("/health", get(health))
        .layer(CorsLayer::permissive())
        .layer(TraceLayer::new_for_http())
}
pub fn router_with_client(client: AnalyticsClient) -> Router {
    Router::new()
        .route("/health", get(health))
        .route("/ready", get(ready))
        .route("/instruments/search", get(search_instruments))
        .route("/instruments/{symbol}/regime", get(regime))
        .route("/instruments/{symbol}/forecast", get(asset_forecast))
        .route("/portfolio/forecast", post(forecast))
        .route("/auth/register", post(auth_register))
        .route("/auth/login", post(auth_login))
        .route("/auth/me", get(auth_me))
        .layer(CorsLayer::permissive())
        .layer(TraceLayer::new_for_http())
        .with_state(Arc::new(client))
}
async fn health() -> Json<HealthResponse> {
    Json(health_response())
}
async fn ready(
    State(client): State<Arc<AnalyticsClient>>,
) -> Result<Json<HealthResponse>, (StatusCode, Json<ErrorResponse>)> {
    let response = client.health().await.map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn search_instruments(
    State(client): State<Arc<AnalyticsClient>>,
    Query(params): Query<SearchQuery>,
) -> Result<Json<Vec<InstrumentSearchResult>>, (StatusCode, Json<ErrorResponse>)> {
    let response = client
        .search(&params.query)
        .await
        .map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn regime(
    State(client): State<Arc<AnalyticsClient>>,
    Path(symbol): Path<String>,
    Query(params): Query<RegimeQuery>,
) -> Result<Json<RegimeResponse>, (StatusCode, Json<ErrorResponse>)> {
    let response = client
        .regime(&symbol, &params.start, &params.end)
        .await
        .map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn asset_forecast(
    State(client): State<Arc<AnalyticsClient>>,
    Path(symbol): Path<String>,
    Query(params): Query<AssetForecastQuery>,
) -> Result<Json<PortfolioForecastResponse>, (StatusCode, Json<ErrorResponse>)> {
    let response = client
        .asset_forecast(
            &symbol,
            &params.start,
            &params.end,
            params.horizon,
            params.path_count,
            params.seed,
        )
        .await
        .map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn forecast(
    State(client): State<Arc<AnalyticsClient>>,
    Json(request): Json<PortfolioForecastRequest>,
) -> Result<Json<PortfolioForecastResponse>, (StatusCode, Json<ErrorResponse>)> {
    validate_forecast_request(&request).map_err(|error| {
        (
            StatusCode::BAD_REQUEST,
            Json(ErrorResponse::bad_request(error)),
        )
    })?;
    let response = client
        .forecast(&request)
        .await
        .map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn auth_register(
    State(client): State<Arc<AnalyticsClient>>,
    Json(request): Json<RegisterRequest>,
) -> Result<Json<TokenResponse>, (StatusCode, Json<ErrorResponse>)> {
    let response = client
        .register(&request)
        .await
        .map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn auth_login(
    State(client): State<Arc<AnalyticsClient>>,
    Json(request): Json<LoginRequest>,
) -> Result<Json<TokenResponse>, (StatusCode, Json<ErrorResponse>)> {
    let response = client.login(&request).await.map_err(map_analytics_error)?;
    Ok(Json(response))
}
async fn auth_me(
    State(client): State<Arc<AnalyticsClient>>,
    headers: HeaderMap,
) -> Result<Json<UserResponse>, (StatusCode, Json<ErrorResponse>)> {
    let token = headers
        .get(AUTHORIZATION)
        .and_then(|value| value.to_str().ok())
        .and_then(|value| value.strip_prefix("Bearer "))
        .map(str::trim)
        .filter(|value| !value.is_empty())
        .ok_or_else(|| {
            (
                StatusCode::UNAUTHORIZED,
                Json(ErrorResponse::unauthorized("authentication required")),
            )
        })?;
    let response = client.me(token).await.map_err(map_analytics_error)?;
    Ok(Json(response))
}
