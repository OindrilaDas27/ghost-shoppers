import pytest

from ghost_shoppers import __version__
from ghost_shoppers.cli import main
from ghost_shoppers.report import NOTICE


def test_version_option(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        main(["--version"])
    assert stop.value.code == 0
    assert capsys.readouterr().out == f"ghost-shoppers {__version__}\n"


def test_run_prints_every_world_and_the_notice(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["run", "--seed", "7", "--seeds", "2"])
    output = capsys.readouterr().out
    for expected in (
        "seed 7",
        "2 seeds (7 to 8)",
        "No campaign",
        "10% off",
        "20% off",
        NOTICE,
    ):
        assert expected in output


def test_negative_seed_is_rejected() -> None:
    with pytest.raises(SystemExit) as stop:
        main(["run", "--seed", "-1"])
    assert stop.value.code == 2


def test_one_seed_skips_the_summary(capsys: pytest.CaptureFixture[str]) -> None:
    main(["run", "--seeds", "1"])
    assert "Across" not in capsys.readouterr().out


def test_zero_seeds_is_rejected() -> None:
    with pytest.raises(SystemExit) as stop:
        main(["run", "--seeds", "0"])
    assert stop.value.code == 2
