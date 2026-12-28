# Architecture

## Overview

One Python process, started from the command line, holds everything in memory.

```
config + seed
      |
      v
shoppers and stock ---- copied into each world
      |
      +--> world A: campaign A --> events --+
      +--> world B: campaign B --> events --+--> comparison report
      +--> world C: campaign C --> events --+
```

## Parts

- **Config** (`default.toml`, `config.py`): one file holding every model
  assumption, checked when it is loaded.
- **Population** (`population.py`): creates the shoppers and products. The
  arrays are read-only.
- **Draws** (`draws.py`): one table of random numbers per decision, made before
  any world runs. Worlds only read them.
- **World** (`world.py`): its own copy of budgets and stock, plus one campaign.
  Worlds never share changing state.
- **Decision model** (`model.py`): formulas that turn a shopper's situation into
  the chance of each action.
- **Event** (`events.py`): an immutable record of one action, tagged with a
  `world_id`.
- **Report** (`report.py`): totals calculated from events, compared across
  worlds and summarised across seeds.

## One day

1. On message days, subscribed shoppers get a message, open or ignore it, and
   may unsubscribe.
2. Shoppers may browse one product.
3. Browsers may try to buy it. Buyers are served in a random arrival order that
   is the same in every world. When stock runs out, the rest are recorded as
   stockouts.

The formulas are in [milestone-1-plan.md](milestone-1-plan.md).

## Rules that keep the comparison fair

- Every world starts with identical shoppers, stock and seed.
- Each random draw is keyed by (shopper, day, decision). An extra purchase in
  one world cannot shift the draws used in another.
- Money is integer paise, which avoids floating-point rounding errors.

## Later

Validation on public data comes next, then Postgres for saved runs, then an
API and a comparison screen. Scaling work happens only if a benchmark shows
the need.
