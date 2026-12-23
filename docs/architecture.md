# Architecture

**Implementation status:** only the command-line placeholder exists. This page
describes the design for milestone 1, which is not built yet.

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

- **Config:** one file holding every model assumption, so none are hidden in
  code.
- **World:** its own copy of the shoppers and stock, plus one campaign. Worlds
  never share changing state.
- **Decision model:** a statistical model that turns a shopper's situation
  into the probability of each action.
- **Event:** an immutable record of one action, tagged with a `world_id`.
- **Report:** totals calculated from events, compared across worlds.

## Rules that keep the comparison fair

- Every world starts with identical shoppers, stock and seed.
- Each random draw is keyed by (shopper, day, decision). An extra purchase in
  one world cannot shift the draws used in another.
- Money is integer paise, which avoids floating-point rounding errors.

## Later

Validation on public data comes next, then Postgres for saved runs, then an
API and a comparison screen. Scaling work happens only if a benchmark shows
the need.
