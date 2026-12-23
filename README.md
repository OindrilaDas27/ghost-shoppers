# Ghost Shoppers

Test a sale on synthetic customers before real ones see it.

> **Status: early scaffold.** The simulator is not built yet. The command
> currently prints its version and nothing else. When results do exist, they
> will come from synthetic shoppers and will not have been validated against
> real customer behaviour. Do not use them to make business decisions.

## The problem

A discount can raise orders and still lose money. It can give margin away to
people who would have bought anyway, sell out popular items, or annoy
customers into unsubscribing. Usually a shop finds this out only after real
customers have seen the sale.

## How forking works

This is the design being built, not something you can run today.

1. Create one set of synthetic shoppers, one stock list and one random seed.
2. Copy all three into several separate "worlds".
3. Run a different campaign in each world, such as no sale or 10% off.
4. Compare profit, orders, stockouts and unsubscribes.

The same shopper gets the same random draws in every world. Differences
between worlds therefore come from the campaign and its knock-on effects,
not from one world having luckier dice.

## Setup

You need [uv](https://docs.astral.sh/uv/), which installs Python 3.12 if it is
missing.

```bash
git clone https://github.com/OindrilaDas27/ghost-shoppers.git
cd ghost-shoppers
uv sync
```

## Commands

| Task | Command |
|---|---|
| Run (prints the version) | `uv run ghost-shoppers` |
| Test | `uv run pytest` |
| Lint | `uv run ruff check .` |
| Format | `uv run ruff format .` |

## Roadmap

Nothing below is built yet.

1. In-memory simulator and comparison report
2. Validation on the public Hillstrom email dataset
3. Postgres for saved runs
4. Spring Boot API and React comparison screen
5. Scaling, only if benchmarks call for it

See [docs/architecture.md](docs/architecture.md) for the design and
[docs/decisions.md](docs/decisions.md) for the reasoning behind it.

## License

[MIT](LICENSE)
