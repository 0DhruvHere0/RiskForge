from riskforge.config import load_database_config
def test_database_config_uses_safe_local_defaults(
    monkeypatch
):
    monkeypatch.delenv(
        "RISKFORGE_DATABASE_URL",
        raising=False
    )
    monkeypatch.delenv(
        "RISKFORGE_DATABASE_POOL_SIZE",
        raising=False
    )
    config=load_database_config()
    assert config.database_url.startswith(
        "postgresql+psycopg://"
    )
    assert config.pool_size==5
    assert config.max_overflow==10
    assert config.pool_pre_ping is True
def test_database_config_reads_environment(
    monkeypatch
):
    monkeypatch.setenv(
        "RISKFORGE_DATABASE_URL",
        "postgresql+psycopg://user:pass@localhost/app"
    )
    monkeypatch.setenv(
        "RISKFORGE_DATABASE_POOL_SIZE",
        "8"
    )
    monkeypatch.setenv(
        "RISKFORGE_DATABASE_MAX_OVERFLOW",
        "12"
    )
    monkeypatch.setenv(
        "RISKFORGE_DATABASE_POOL_PRE_PING",
        "false"
    )
    config=load_database_config()
    assert config.database_url==(
        "postgresql+psycopg://user:pass@localhost/app"
    )
    assert config.pool_size==8
    assert config.max_overflow==12
    assert config.pool_pre_ping is False