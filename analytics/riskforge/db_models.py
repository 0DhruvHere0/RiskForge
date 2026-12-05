from datetime import datetime
from decimal import Decimal
from sqlalchemy import JSON
from sqlalchemy import ForeignKey
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from .db_base import Base
from .db_base import TimestampMixin
class User(TimestampMixin, Base):
    __tablename__="users"
    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    email: Mapped[str]=mapped_column(
        String(320),
        unique=True,
        index=True,
        nullable=False
    )
    password_hash: Mapped[str|None]=mapped_column(
        String(255),
        nullable=True
    )
    display_name: Mapped[str|None]=mapped_column(
        String(120),
        nullable=True
    )
    portfolios: Mapped[list["Portfolio"]]=relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )
    preferences: Mapped["UserPreference|None"]=relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    broker_connections: Mapped[list["BrokerConnection"]]=relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )
    saved_analyses: Mapped[list["SavedAnalysis"]]=relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )
class Portfolio(TimestampMixin, Base):
    __tablename__="portfolios"
    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    user_id: Mapped[int]=mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    name: Mapped[str]=mapped_column(
        String(120),
        nullable=False
    )
    base_currency: Mapped[str]=mapped_column(
        String(3),
        nullable=False,
        default="INR"
    )
    user: Mapped["User"]=relationship(
        back_populates="portfolios"
    )
    holdings: Mapped[list["Holding"]]=relationship(
        back_populates="portfolio",
        cascade="all, delete-orphan"
    )
    saved_analyses: Mapped[list["SavedAnalysis"]]=relationship(
        back_populates="portfolio"
    )
class Holding(TimestampMixin, Base):
    __tablename__="holdings"
    __table_args__=(
        UniqueConstraint(
            "portfolio_id",
            "symbol",
            name="uq_holdings_portfolio_symbol"
        ),
    )
    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    portfolio_id: Mapped[int]=mapped_column(
        ForeignKey("portfolios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    symbol: Mapped[str]=mapped_column(
        String(32),
        nullable=False
    )
    instrument_type: Mapped[str]=mapped_column(
        String(32),
        nullable=False
    )
    quantity: Mapped[Decimal]=mapped_column(
        Numeric(24, 8),
        nullable=False
    )
    purchase_price: Mapped[Decimal]=mapped_column(
        Numeric(24, 8),
        nullable=False
    )
    currency: Mapped[str]=mapped_column(
        String(3),
        nullable=False
    )
    portfolio: Mapped["Portfolio"]=relationship(
        back_populates="holdings"
    )
class UserPreference(TimestampMixin, Base):
    __tablename__="user_preferences"
    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    user_id: Mapped[int]=mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )
    theme: Mapped[str]=mapped_column(
        String(16),
        nullable=False,
        default="dark"
    )
    default_horizon_years: Mapped[int]=mapped_column(
        nullable=False,
        default=10
    )
    user: Mapped["User"]=relationship(
        back_populates="preferences"
    )
class BrokerConnection(TimestampMixin, Base):
    __tablename__="broker_connections"
    __table_args__=(
        UniqueConstraint(
            "user_id",
            "provider",
            "external_account_id",
            name="uq_broker_connections_account"
        ),
    )
    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    user_id: Mapped[int]=mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    provider: Mapped[str]=mapped_column(
        String(32),
        nullable=False
    )
    external_account_id: Mapped[str]=mapped_column(
        String(128),
        nullable=False
    )
    encrypted_access_token: Mapped[str|None]=mapped_column(
        String(4096),
        nullable=True
    )
    token_expires_at: Mapped[datetime|None]=mapped_column(
        nullable=True
    )
    user: Mapped["User"]=relationship(
        back_populates="broker_connections"
    )
class SavedAnalysis(TimestampMixin, Base):
    __tablename__="saved_analyses"
    id: Mapped[int]=mapped_column(
        primary_key=True
    )
    user_id: Mapped[int]=mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    portfolio_id: Mapped[int|None]=mapped_column(
        ForeignKey("portfolios.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    analysis_type: Mapped[str]=mapped_column(
        String(64),
        nullable=False
    )
    request_payload: Mapped[dict]=mapped_column(
        JSON,
        nullable=False
    )
    response_payload: Mapped[dict]=mapped_column(
        JSON,
        nullable=False
    )
    user: Mapped["User"]=relationship(
        back_populates="saved_analyses"
    )
    portfolio: Mapped["Portfolio|None"]=relationship(
        back_populates="saved_analyses"
    )