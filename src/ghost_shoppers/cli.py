"""Command-line entry point."""

import argparse
from collections.abc import Sequence

from ghost_shoppers import __version__
from ghost_shoppers.config import Config, load_config
from ghost_shoppers.report import NOTICE, Summary, comparison, summarise
from ghost_shoppers.world import run_worlds


def summaries_for(config: Config, seed: int) -> dict[str, Summary]:
    stock = config.catalogue.starting_stock
    return {
        name: summarise(result.events, stock)
        for name, result in run_worlds(config, seed).items()
    }


def whole_number(text: str) -> int:
    if not text.isdecimal():
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number from 0 up")
    return int(text)


def run(seed: int) -> None:
    config = load_config()
    size = config.simulation
    print(f"{size.shoppers:,} shoppers, {size.days} days, seed {seed}\n")
    print(comparison(summaries_for(config, seed)))
    print(f"\n{NOTICE}")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="ghost-shoppers", description="Test a sale on synthetic customers."
    )
    parser.add_argument(
        "--version", action="version", version=f"ghost-shoppers {__version__}"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run", help="compare campaigns")
    run_parser.add_argument("--seed", type=whole_number, default=42)
    args = parser.parse_args(argv)
    run(args.seed)
