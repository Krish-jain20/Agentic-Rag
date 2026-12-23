"""Monthly review documents. Their numbers come from a seeded generator, so they are always the same."""

import random

SEED = 20250114
MONTHS = ["January", "February", "March", "April", "May", "June"]
CATEGORIES = ["Furniture", "Lighting", "Kitchen", "Garden", "Textiles"]
BASE_ORDERS = {"Furniture": 3100, "Lighting": 5200, "Kitchen": 8400, "Garden": 2300, "Textiles": 6100}
BASE_VALUE = {"Furniture": 612, "Lighting": 214, "Kitchen": 163, "Garden": 188, "Textiles": 121}
COMMENTS = {
    "January": "January was quiet after the holidays. Kitchen products held up best. The returns desk worked through the December parcels until the 20th.",
    "February": "The new returns policy started on 1 February. Contacts about return fees fell, but contacts about the longer window rose in the first two weeks.",
    "March": "The payment gateway outage on 12 March cost us one afternoon of card sales. The effect on the whole month was small.",
    "April": "The new shipping policy started on 1 April. The scanner failure in Campinas on 19 April delayed parcels just before a long weekend.",
    "May": "Garden sales grew with the dry weather. The wrong price import on 27 May created many small kitchen orders at very low prices.",
    "June": "Lighting was hurt by the recall of one reading lamp. The winter campaign brought new customers for textiles.",
}


REGIONS = ["Southeast", "South", "Northeast", "Centre-West", "North"]
CARRIERS = ["Rota Azul", "Veloz Cargas", "Ponte Expressa"]


def money(value: int) -> str:
    return f"R$ {value:,}"


def build() -> dict[str, tuple[str, str]]:
    rng = random.Random(SEED)  # noqa: S311  (repeatable test data, not security)
    docs: dict[str, tuple[str, str]] = {}
    for number, month in enumerate(MONTHS, start=1):
        rows, total_orders, total_gmv, total_refunds = [], 0, 0, 0
        for cat in CATEGORIES:
            orders = round(BASE_ORDERS[cat] * rng.uniform(0.85, 1.2))
            gmv = round(orders * BASE_VALUE[cat] * rng.uniform(0.94, 1.07))
            refunds = round(gmv * rng.uniform(0.018, 0.062))
            total_orders, total_gmv = total_orders + orders, total_gmv + gmv
            total_refunds += refunds
            key = f"rev{number}_{cat.lower()}"
            rows.append(f"| [[{key}|{cat} | {orders:,} | {money(gmv)} | {money(refunds)}]] |")
        chat, email, phone = (rng.randint(*r) for r in ((9000, 14000), (3000, 5200), (2100, 3900)))
        wait = rng.randint(70, 190)
        cost = [rng.randint(*r) * 1000 for r in ((410, 520), (620, 790), (150, 240), (95, 160))]
        names = ["Warehouse staff", "Carriers", "Packaging", "Warehouse rent and energy"]
        cost_rows = "\n".join(
            f"| [[rev{number}_cost{i}|{n} | {money(c)}]] |" for i, (n, c) in enumerate(zip(names, cost, strict=True))
        )
        shares = [rng.uniform(*r) for r in ((44, 52), (15, 19), (14, 18), (7, 10))]
        regional = [round(total_orders * s / 100) for s in shares]
        regional.append(total_orders - sum(regional))  # the regions always add up to the total
        region_rows = "\n".join(
            f"| [[rev{number}_region{i}|{r} | {n:,} | {rng.uniform(5.5, 16.5):.1f} days]] |"
            for i, (r, n) in enumerate(zip(REGIONS, regional, strict=True))
        )
        carrier_rows = "\n".join(
            f"| [[rev{number}_carrier{i}|{c} | {rng.randint(4200, 11800):,} | {rng.randint(18, 160)}]] |"
            for i, c in enumerate(CARRIERS)
        )
        body = f"""
# 1. Overview
Document ID: REV-2025-{number:02d}. Period: 1 to {[31, 28, 31, 30, 31, 30][number - 1]} {month} 2025. Prepared by: Finance Operations. Terms such as GMV and refund rate are defined in the glossary GLO-001.
{COMMENTS[month]}
# 2. Sales by category
| Category | Orders | GMV | Refunded value |
{chr(10).join(rows)}
| [[rev{number}_total|Total | {total_orders:,} | {money(total_gmv)} | {money(total_refunds)}]] |
The table counts orders by the date they were placed. An order with items from two categories is counted in the category with the higher value.
---
# 3. Customer support
| Channel | Contacts |
| [[rev{number}_chat|Chat | {chat:,}]] |
| [[rev{number}_email|Email | {email:,}]] |
| [[rev{number}_phone|Phone | {phone:,}]] |
[[rev{number}_wait|The average first response time in chat was {wait} seconds in {month} 2025.]] The target is in the support handbook.
# 4. Fulfilment cost
| Cost group | Amount |
{cost_rows}
Costs cover all three warehouses. Costs of the head office are not included. Corrections after the closing date appear in the next month.
# 5. Next month
Open points are followed in the operations meeting. Category managers send their comments before the fifth working day.
---
# 6. Orders by region
| Region | Orders | Average delivery time |
{region_rows}
The region is taken from the delivery address. The delivery time is counted as described in the delivery performance standard POL-DLV-011. Regions with long distances have a longer delivery time, so a direct comparison between regions is not a judgement about the local teams. A change of more than one day against the month before is explained in the logistics meeting.
# 7. Parcels by carrier
| Carrier | Parcels | Damage cases |
{carrier_rows}
The table shows parcels from our own warehouses only. Parcels that sellers send themselves are not included, so the number of parcels is lower than the number of orders. A damage case is counted in the month in which the customer reported it. The cause of each case is decided later under the damaged goods policy POL-DMG-009, so this table does not say that the carrier was at fault.
# 8. How this review is made
Finance Operations collects the numbers on the third working day of the next month. Each team checks its own table and answers by the end of the fourth working day. The review is published on the sixth working day. Numbers that change later are not corrected in this document. They appear as a correction in the next review, with a short reason, so that everybody works with the same version.
Contacts are counted once per conversation. A customer who writes in the chat and then calls is counted in both channels. The first response time leaves out automatic answers and messages that arrive outside the opening hours. Costs are booked in the month in which the service was used, even if the invoice arrives later.
Questions about this review go to the channel of Finance Operations. Please name the table and the row. Screenshots without a page number are hard to follow.
"""
        docs[f"REV-2025-{number:02d}_monthly-review-{month.lower()}"] = (
            f"Monthly Review {month} 2025",
            body,
        )
    return docs
