# Ghost Shoppers

Test a sale on synthetic customers before real ones see it.

> **Status: first working version.** The simulator runs from the command line.
> Its shoppers are synthetic, every number in the model is a guess, and nothing
> has been validated against real customer behaviour. Do not use the results to
> make business decisions.

## The problem

A discount can raise orders and still lose money. It can give margin away to
people who would have bought anyway, sell out popular items, or annoy
customers into unsubscribing. Usually a shop finds this out only after real
customers have seen the sale.

## How forking works

1. Create one set of synthetic shoppers, one stock list and one random seed.
2. Copy all three into several separate "worlds".
3. Run a different campaign in each world: no campaign, 10% off and 20% off.
4. Compare profit, orders, stockouts and unsubscribes.

The same shopper gets the same random draws in every world. Differences
between worlds therefore come from the campaign and its knock-on effects,
not from one world having luckier dice.

## Example

`uv run ghost-shoppers run --seed 42` prints this comparison, followed by a
summary across 20 seeds:

```
World                   Orders    Revenue    Profit  Lost orders  Sold out  Unsubscribes
----------------------  ------  ---------  --------  -----------  --------  ------------
No campaign                332   ₹460,071  ₹184,029            0         0             0
10% off                    536   ₹676,133  ₹225,378           50         9            88
20% off                    593   ₹694,730  ₹173,683          197        19            88
10% off vs No campaign    +204  +₹216,062  +₹41,350          +50        +9           +88
20% off vs No campaign    +261  +₹234,659  -₹10,346         +197       +19           +88
```

Here 20% off brings in the most orders but the least profit. That follows from
the assumptions, so it is not evidence about real sales. "No campaign" also
sends no messages, so the gaps combine the effects of messages and discounts.

Every assumption is in
[default.toml](src/ghost_shoppers/default.toml).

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
| Compare campaigns | `uv run ghost-shoppers run` |
| Choose the seed and how many to summarise | `uv run ghost-shoppers run --seed 7 --seeds 50` |
| Test | `uv run pytest` |
| Lint | `uv run ruff check .` |
| Format | `uv run ruff format .` |

## Roadmap

1. In-memory simulator and comparison report (**built**)
2. Validation on the public Hillstrom email dataset
3. Postgres for saved runs
4. Spring Boot API and React comparison screen
5. Scaling, only if benchmarks call for it

Items 2 to 5 are not built yet.

See [docs/architecture.md](docs/architecture.md) for the design and
[docs/decisions.md](docs/decisions.md) for the reasoning behind it.

## License

[MIT](LICENSE)
