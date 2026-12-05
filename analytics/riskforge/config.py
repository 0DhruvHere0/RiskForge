from dataclasses import dataclass
import os
from dotenv import load_dotenv
load_dotenv()
@dataclass(frozen=True)
class MarketDataConfig:
    alphavantage_api_key: str
    twelve_data_api_key: str
    alphavantage_base_url: str
    twelve_data_base_url: str
@dataclass(frozen=True)
class DatabaseConfig:
    database_url: str
    pool_size: int
    max_overflow: int
    pool_pre_ping: bool
def load_market_data_config():
    return MarketDataConfig(
        os.getenv(
            "ALPHAVANTAGE_API_KEY",
            ""
        ),
        os.getenv(
            "TWELVEDATA_API_KEY",
            ""
        ),
        os.getenv(
            "ALPHAVANTAGE_BASE_URL",
            "https://www.alphavantage.co"
        ),
        os.getenv(
            "TWELVEDATA_BASE_URL",
            "https://api.twelvedata.com"
        )
    )
def load_database_config():
    return DatabaseConfig(
        database_url=os.getenv(
            "RISKFORGE_DATABASE_URL",
            "postgresql+psycopg://riskforge:riskforge@127.0.0.1:5432/riskforge"
        ),
        pool_size=int(
            os.getenv(
                "RISKFORGE_DATABASE_POOL_SIZE",
                "5"
            )
        ),
        max_overflow=int(
            os.getenv(
                "RISKFORGE_DATABASE_MAX_OVERFLOW",
                "10"
            )
        ),
        pool_pre_ping=os.getenv(
            "RISKFORGE_DATABASE_POOL_PRE_PING",
            "true"
        ).lower()=="true"
    )
@dataclass(frozen=True)
class AuthConfig:
    jwt_secret: str
    access_token_minutes: int
    jwt_algorithm: str
def load_auth_config():
    environment=os.getenv(
        "RISKFORGE_ENV",
        "development"
    ).lower()
    secret=os.getenv(
        "RISKFORGE_JWT_SECRET",
        ""
    ).strip()
    access_token_minutes=int(
        os.getenv(
            "RISKFORGE_ACCESS_TOKEN_MINUTES",
            "60"
        )
    )
    if environment=="production" and len(secret)<32:
        raise ValueError(
            "RISKFORGE_JWT_SECRET must contain at least 32 characters in production"
        )
    if access_token_minutes<=0:
        raise ValueError(
            "RISKFORGE_ACCESS_TOKEN_MINUTES must be positive"
        )
    if not secret:
        secret="development-only-riskforge-secret"
    return AuthConfig(
        jwt_secret=secret,
        access_token_minutes=access_token_minutes,
        jwt_algorithm="HS256"
    )