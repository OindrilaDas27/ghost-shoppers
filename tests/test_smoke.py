import pytest

from ghost_shoppers import __version__
from ghost_shoppers.cli import main


def test_cli_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert capsys.readouterr().out == f"ghost-shoppers {__version__}\n"
