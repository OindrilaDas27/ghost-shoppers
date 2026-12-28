import pytest

from ghost_shoppers.config import Config, load_config


@pytest.fixture
def config() -> Config:
    return load_config()
