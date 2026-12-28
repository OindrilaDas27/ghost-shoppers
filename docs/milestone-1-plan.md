# Milestone 1 plan: in-memory simulator

**Status:** built, following approval on 2026-12-28. Every number is an assumption, not a
measurement of real shoppers.

## Goal

`uv run ghost-shoppers run --seed 42` runs 1,000 shoppers for 14 days in three
worlds (no campaign, 10% off, 20% off) and prints a comparison.

## Starting state

Created once from the seed, then copied into each world.

**Each shopper has:**

| Trait | Proposed values |
|---|---|
| Budget for the 14 days | ₹1,000 to ₹10,000, evenly spread |
| Favourite category | One of 5, equally likely |
| Discount sensitivity | 0 to 1, evenly spread |
| Fatigue added per message | 0.05 to 0.30, evenly spread |

**Catalogue:** 20 products, 4 in each of 5 categories. Prices run from ₹300 to
₹3,000, cost is 60% of the full price, and each product starts with 30 units.
There is no restocking.

All of these values live in one file, `src/ghost_shoppers/default.toml`, read
with Python's built-in `tomllib`.

## Campaigns

| World | Sitewide price | Messages |
|---|---|---|
| No campaign | Full price | None |
| 10% off | 10% off for all 14 days | Days 1, 4, 7, 10 and 13 |
| 20% off | 20% off for all 14 days | Same days |

## One shopper's day

1. **Message.** On a message day, each subscribed shopper gets one. They open
   it or ignore it.
2. **Unsubscribe.** After a message, they may unsubscribe. They can still shop
   but get no more messages.
3. **Browse.** They look at one product or none. It comes from their favourite
   category 70% of the time, and otherwise from the whole catalogue.
4. **Buy.** They try to buy one unit of that product, or leave.

| Chance | Proposed formula |
|---|---|
| Open | `0.30 × (1 − fatigue)` |
| Unsubscribe | `0.05 × fatigue` |
| Browse | `0.10`, or `0.50` if they opened a message that day |

Fatigue starts at 0 and stays between 0 and 1. Each day it falls by 10%, and
each message then adds the shopper's own fatigue amount.

## Chance of buying

```
score = −1.5
        + 0.8 × (1 if the product is in their favourite category, else 0)
        + sensitivity × (discount percent ÷ 10)
        − 1.0 × (price paid ÷ budget left)

chance = 1 ÷ (1 + e^(−score))
```

If the price is more than the budget left, the chance is 0.

In plain words: start from a low interest level. Add points if they like the
category and if the discount appeals to them. Take points away if the item
would use up much of their budget. The last line, a logistic curve, turns any
score into a chance between 0 and 1.

**Worked example:** a ₹1,000 product in the shopper's favourite category, with
₹4,000 left to spend and a sensitivity of 0.5.

| World | Price paid | Score | Chance | Shared draw 0.45 |
|---|---|---|---|---|
| No campaign | ₹1,000 | −1.5 + 0.8 + 0 − 0.25 = −0.95 | 27.9% | Doesn't buy |
| 10% off | ₹900 | −1.5 + 0.8 + 0.5 − 0.225 = −0.425 | 39.5% | Doesn't buy |
| 20% off | ₹800 | −1.5 + 0.8 + 1.0 − 0.20 = 0.10 | 52.5% | Buys |

A discount helps twice: directly through sensitivity, and slightly through the
lower price. This is deliberate, because the second effect is about
affordability.

## Money

All amounts are integer paise.

```
price paid = (full price × (100 − discount) + 50) // 100     rounds to nearest
profit     = sum over orders of (price paid − cost)
```

Profit excludes delivery, message costs, returns and the future value of a lost
subscriber.

**What the cost assumption does:** at 60% cost, a ₹1,000 product earns ₹400 at
full price, ₹300 at 10% off and ₹200 at 20% off. For the same mix of products,
10% off needs 1.33 times the orders to match full-price profit, and 20% off
needs twice as many. The cost level could decide which campaign wins.

## When several shoppers want the last item

Each shopper has a shared "arrival" draw for each day. Buyers of a product are
served in that order, lowest first, until stock reaches zero. Exact ties go to
the lower shopper number.

Anyone too late gets a `stockout` event. They pay nothing, keep their budget
and don't switch to another product that day. They may browse again later.

The report shows both **lost orders** (attempts that failed) and **products
sold out**.

Using the same arrival order in every world is fair to all campaigns. Always
serving shopper 1 first would favour the same people every day.

## Shared random draws in NumPy

Before any world runs, make one read-only table per decision:

```python
seq = np.random.SeedSequence(seed, spawn_key=(decision_id,))
draws = np.random.default_rng(seq).random((shoppers, days))
```

Every world looks up `draws[shopper, day]` and acts if the draw is below the
chance. Worlds never create random numbers themselves, so one world's events
can't shift another's.

There are seven tables: open, unsubscribe, browse, use favourite category,
product, buy and arrival. At 1,000 shoppers and 14 days they take 784 KB.
Separate decision numbers are used to create shoppers and products.

Checked with the locked NumPy version:

- Adding a new decision doesn't change existing draws.
- Adding shoppers doesn't change existing shoppers' draws.
- Changing the number of days **does** change them. Runs of different lengths
  can't be compared shopper by shopper.

NumPy may change its random streams between versions, so identical results are
promised only with the same `uv.lock`.

**Alternative:** a separate generator for each shopper, day and decision. It
allows any run length, but creating that many generators is slower.

## Code layout

| File | Job |
|---|---|
| `default.toml`, `config.py` | Assumptions, loading and validation |
| `population.py` | Creates shoppers and products |
| `draws.py` | Shared random tables |
| `model.py` | The four chance formulas, with no state |
| `events.py` | Immutable event records with a `world_id` |
| `world.py` | Runs one world day by day |
| `report.py` | Adds up events only, never world state |
| `cli.py` | The `run` command |

A shopper makes at most one buying attempt a day, so chances can be calculated
for all shoppers at once. Only the last-item step needs ordering.

## Report

One row per world: orders, revenue, profit, lost orders, products sold out and
unsubscribes, plus the difference from no campaign. A line under the table says
the results are synthetic and not validated.

## Tests

| Claim | Test |
|---|---|
| Same seed, same results | Two runs give equal event lists. A different seed gives a different list. |
| Same campaign, same world | Two worlds with the same campaign match event for event, ignoring `world_id`. |
| Worlds don't affect each other | Running them in reverse order changes nothing, and the starting state is unmodified. |
| Stock never goes negative | With 1 unit per product, stock is checked after every sale. Units sold plus units left equals starting stock. |
| Last item is fair | Three buyers and one unit: the lowest arrival draw wins and the other two get `stockout` events. |
| Profit adds up | A small hand-calculated case, and report profit equals the sum over individual orders. |
| Formula is right | The three worked examples above. |
| Budgets hold | No shopper spends more than their budget. |
| Unsubscribing works | No messages reach a shopper after they unsubscribe. |

## Commits

1. `feat: add config and validation`
2. `feat: create shoppers and catalogue`
3. `feat: add shared random draws`
4. `feat: add choice formulas`
5. `feat: add events and world loop`
6. `feat: handle last-item conflicts`
7. `feat: add comparison report`
8. `feat: add run command`
9. `feat: summarise several seeds`
10. `docs: describe the simulator`

Each commit includes its own tests.

## Known weaknesses

- With the same message days, and discounts that don't affect opening or
  unsubscribing, the 10% and 20% worlds will have **identical unsubscribes**.
- No campaign means no messages, so its gap to the other worlds mixes the
  effect of messages with the effect of the discount.
- Lost subscribers cost nothing in profit, which favours campaigns.
- Shoppers don't wait for sales or stock up, which also favours discounts.
- One seed is one sample. A small gap between campaigns may be luck.

## Decisions made on approval

1. The no-campaign world sends no messages.
2. Everyone sees the sale price, not only shoppers who open a message.
3. A bigger discount doesn't make people more likely to open a message.
4. Products cost 60% of full price and start with 30 units each.
5. Unsubscribes are reported separately and don't reduce profit.
6. The report also summarises 20 seeds.
