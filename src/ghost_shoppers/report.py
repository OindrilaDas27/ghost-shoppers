"""Turns events into totals and tables. It never looks inside a world."""

from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from ghost_shoppers.events import Event, EventType

NOTICE = "Synthetic results based on guesses. Not validated against real customers."


@dataclass(frozen=True)
class Summary:
    orders: int
    revenue_paise: int
    profit_paise: int
    lost_orders: int
    products_sold_out: int
    unsubscribes: int


def summarise(events: Iterable[Event], starting_stock: int) -> Summary:
    counts: Counter[EventType] = Counter()
    sold: Counter[int] = Counter()
    revenue = cost = 0
    for event in events:
        counts[event.type] += 1
        if event.type is EventType.ORDERED:
            sold[event.product] += 1
            revenue += event.paid_paise
            cost += event.cost_paise
    return Summary(
        orders=counts[EventType.ORDERED],
        revenue_paise=revenue,
        profit_paise=revenue - cost,
        lost_orders=counts[EventType.STOCKOUT],
        products_sold_out=sum(units == starting_stock for units in sold.values()),
        unsubscribes=counts[EventType.UNSUBSCRIBED],
    )


def rupees(paise: int, signed: bool = False) -> str:
    """Format paise to the nearest rupee, for display only."""
    whole = (abs(paise) + 50) // 100
    sign = "-" if paise < 0 and whole else "+" if signed and whole else ""
    return f"{sign}₹{whole:,}"


def table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    widths = [max(map(len, column)) for column in zip(headers, *rows, strict=True)]
    lines = []
    for row in (headers, ["-" * width for width in widths], *rows):
        first = row[0].ljust(widths[0])
        rest = [c.rjust(w) for c, w in zip(row[1:], widths[1:], strict=True)]
        lines.append("  ".join([first, *rest]))
    return "\n".join(lines)


def comparison(summaries: dict[str, Summary]) -> str:
    """Compare worlds with the first one, which is the baseline."""
    baseline, *others = summaries
    base = summaries[baseline]
    totals = [
        [
            name,
            f"{s.orders:,}",
            rupees(s.revenue_paise),
            rupees(s.profit_paise),
            f"{s.lost_orders:,}",
            f"{s.products_sold_out:,}",
            f"{s.unsubscribes:,}",
        ]
        for name, s in summaries.items()
    ]
    changes = [
        [
            f"{name} vs {baseline}",
            f"{s.orders - base.orders:+,}",
            rupees(s.revenue_paise - base.revenue_paise, signed=True),
            rupees(s.profit_paise - base.profit_paise, signed=True),
            f"{s.lost_orders - base.lost_orders:+,}",
            f"{s.products_sold_out - base.products_sold_out:+,}",
            f"{s.unsubscribes - base.unsubscribes:+,}",
        ]
        for name, s in summaries.items()
        if name in others
    ]
    headers = ["World", "Orders", "Revenue", "Profit"]
    headers += ["Lost orders", "Sold out", "Unsubscribes"]
    return table(headers, totals + changes)


def across_seeds(runs: Sequence[dict[str, Summary]]) -> str:
    """Show how much each world's profit gap to the baseline varies by seed."""
    baseline, *others = runs[0]
    rows = []
    for name in others:
        gaps = sorted(
            run[name].profit_paise - run[baseline].profit_paise for run in runs
        )
        rows.append(
            [
                f"{name} vs {baseline}",
                rupees(round(sum(gaps) / len(gaps)), signed=True),
                rupees(gaps[0], signed=True),
                rupees(gaps[-1], signed=True),
                f"{sum(gap > 0 for gap in gaps)} of {len(gaps)}",
            ]
        )
    headers = ["Profit change", "Average", "Lowest", "Highest", "Seeds with a gain"]
    return table(headers, rows)
