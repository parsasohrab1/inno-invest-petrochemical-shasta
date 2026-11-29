"""Linear production planning for the sample complexes.

The program maximises quarterly margin by choosing feedstock modes and the
product slate, subject to unit capacities and feedstock limits. It is the same
family of problem as a planning LP. It is not Aspen PIMS and it does not use
that product's assay library or recursive pooling.

Capital priority is the margin unlocked by relaxing one capacity at a time.
"""

from __future__ import annotations

TOL = 1e-8

# Coproduct prices are linked to a booked series. They are sample planning
# prices, not exchange assessments.
LINKS = {
    "propane": ("ethane", 1.35),
    "propylene": ("ethylene", 0.92),
    "pygas": ("naphtha", 0.78),
    "benzene": ("px", 0.78),
    "ox": ("px", 0.90),
}

PRODUCTS = [
    {"id": "methanol", "name": "متانول", "freight": 24},
    {"id": "urea", "name": "اوره", "freight": 31},
    {"id": "ethylene", "name": "اتیلن", "freight": 18},
    {"id": "propylene", "name": "پروپیلن", "freight": 18},
    {"id": "pygas", "name": "بنزین پیرولیز", "freight": 12},
    {"id": "px", "name": "پارازایلین", "freight": 20},
    {"id": "benzene", "name": "بنزن", "freight": 16},
    {"id": "ox", "name": "اورتوزایلین", "freight": 16},
]

FEEDS = [
    {"id": "gas", "name": "گاز طبیعی", "series": "gas_feed", "limit": 260_000},
    {"id": "ammonia", "name": "آمونیاک", "series": "ammonia", "limit": 140_000},
    {"id": "ethane", "name": "اتان", "series": "ethane", "limit": 150_000},
    {"id": "propane", "name": "پروپان", "series": None, "limit": 40_000},
    {"id": "naphtha", "name": "نفتا", "series": "naphtha", "limit": 130_000},
]

UNITS = [
    {"id": "meoh-reactor", "name": "راکتور متانول", "plant": "متانول", "limit": 290_000},
    {"id": "urea-reactor", "name": "واحد اوره", "plant": "اوره", "limit": 210_000},
    {"id": "olefin-furnace", "name": "کوره‌های الفین", "plant": "الفین", "limit": 175_000},
    {"id": "ethylene-recovery", "name": "بازیابی اتیلن", "plant": "الفین", "limit": 150_000},
    {"id": "propylene-splitter", "name": "برج پروپیلن", "plant": "الفین", "limit": 40_000},
    {"id": "arom-reformer", "name": "ریفورمر آروماتیک", "plant": "آروماتیک", "limit": 110_000},
    {"id": "px-recovery", "name": "بازیابی پارازایلین", "plant": "آروماتیک", "limit": 110_000},
]

# Yields are tons of product per ton of feed. The base modes match the spread
# identity (one over the company feed factor). Alternate modes are the slate
# and feedstock choices the planner is allowed to switch on.
MODES = [
    {
        "id": "meoh-gas",
        "name": "متانول از گاز",
        "plant": "متانول",
        "feed": "gas",
        "yields": {"methanol": 1 / 0.82},
        "loads": {"meoh-reactor": 1 / 0.82},
        "energy_per_product": {"methanol": 16},
        "current_product": {"methanol": 250_000},
    },
    {
        "id": "urea-ammonia",
        "name": "اوره از آمونیاک",
        "plant": "اوره",
        "feed": "ammonia",
        "yields": {"urea": 1 / 0.58},
        "loads": {"urea-reactor": 1 / 0.58},
        "energy_per_product": {"urea": 22},
        "current_product": {"urea": 180_000},
    },
    {
        "id": "crack-ethane",
        "name": "کراکینگ اتان",
        "plant": "الفین",
        "feed": "ethane",
        "yields": {"ethylene": 1 / 1.15, "propylene": 0.04, "pygas": 0.03},
        "loads": {"olefin-furnace": 1, "ethylene-recovery": 1 / 1.15, "propylene-splitter": 0.04},
        "energy_per_product": {"ethylene": 48},
        "current_product": {"ethylene": 120_000},
    },
    {
        "id": "crack-propane",
        "name": "کراکینگ پروپان",
        "plant": "الفین",
        "feed": "propane",
        "yields": {"ethylene": 0.48, "propylene": 0.20, "pygas": 0.08},
        "loads": {"olefin-furnace": 1, "ethylene-recovery": 0.48, "propylene-splitter": 0.20},
        "energy_per_product": {"ethylene": 52},
        "current_product": {},
    },
    {
        "id": "crack-naphtha",
        "name": "کراکینگ نفتا",
        "plant": "الفین",
        "feed": "naphtha",
        "yields": {"ethylene": 0.32, "propylene": 0.16, "pygas": 0.20, "benzene": 0.05},
        "loads": {"olefin-furnace": 1, "ethylene-recovery": 0.32, "propylene-splitter": 0.16},
        "energy_per_product": {"ethylene": 60},
        "current_product": {},
    },
    {
        "id": "reform-px",
        "name": "شدت بالای پارازایلین",
        "plant": "آروماتیک",
        "feed": "naphtha",
        "yields": {"px": 1 / 1.02, "benzene": 0.02, "ox": 0.015},
        "loads": {"arom-reformer": 1, "px-recovery": 1 / 1.02},
        "energy_per_product": {"px": 36},
        "current_product": {"px": 90_000},
    },
    {
        "id": "reform-bz",
        "name": "شدت بالای بنزن",
        "plant": "آروماتیک",
        "feed": "naphtha",
        "yields": {"px": 0.35, "benzene": 0.40, "ox": 0.05},
        "loads": {"arom-reformer": 1, "px-recovery": 0.35},
        "energy_per_product": {"px": 34},
        "current_product": {},
    },
]

PROJECTS = [
    {"id": "meoh-debottleneck", "name": "رفع گلوگاه متانول", "resource": "meoh-reactor", "extra": 32_000, "capex": 12_000_000},
    {"id": "ethane-supply", "name": "تأمین اضافه اتان", "resource": "ethane", "extra": 20_000, "capex": 6_000_000},
    {"id": "olefin-furnace", "name": "افزایش ظرفیت کوره الفین", "resource": "olefin-furnace", "extra": 25_000, "capex": 18_000_000},
    {"id": "propane-tank", "name": "مخزن خوراک پروپان", "resource": "propane", "extra": 20_000, "capex": 4_500_000},
    {"id": "px-recovery", "name": "افزایش ظرفیت بازیابی پارازایلین", "resource": "px-recovery", "extra": 12_000, "capex": 8_000_000},
]

PAYBACK_LIMIT = 20


def linprog_max(cost: list[float], matrix: list[list[float]], limits: list[float]) -> tuple[list[float], list[float]]:
    """Maximise cost·x subject to matrix x <= limits and x >= 0.

    Returns the primal solution and one shadow price per row. The shadow price
    is the objective gain from one extra unit of that row's right-hand side.
    """
    if any(limit < -TOL for limit in limits):
        raise ValueError("negative right-hand side")
    columns = len(cost)
    rows = len(limits)
    width = columns + rows + 1
    tableau = [[0.0] * width for _ in range(rows + 1)]
    basis = [columns + index for index in range(rows)]
    for row, limit in enumerate(limits):
        for column, coefficient in enumerate(matrix[row]):
            tableau[row][column] = coefficient
        tableau[row][columns + row] = 1.0
        tableau[row][-1] = limit
    for column, value in enumerate(cost):
        tableau[rows][column] = value

    for _ in range(columns + rows + 8):
        enter = next((column for column in range(columns + rows) if tableau[rows][column] > TOL), None)
        if enter is None:
            break
        leave = None
        best_ratio = None
        for row in range(rows):
            column = tableau[row][enter]
            if column <= TOL:
                continue
            ratio = tableau[row][-1] / column
            better = best_ratio is None or ratio < best_ratio - TOL
            tie = best_ratio is not None and abs(ratio - best_ratio) <= TOL and basis[row] < basis[leave]
            if better or tie:
                best_ratio = ratio
                leave = row
        if leave is None:
            raise ValueError("unbounded production plan")
        pivot = tableau[leave][enter]
        for column in range(width):
            tableau[leave][column] /= pivot
        for row in range(rows + 1):
            if row == leave:
                continue
            factor = tableau[row][enter]
            if abs(factor) <= TOL:
                continue
            for column in range(width):
                tableau[row][column] -= factor * tableau[leave][column]
        basis[leave] = enter
    else:
        raise ValueError("production plan did not converge")

    solution = [0.0] * columns
    for row, variable in enumerate(basis):
        if variable < columns:
            solution[variable] = max(0.0, tableau[row][-1])
    shadow = []
    for row in range(rows):
        slack = columns + row
        if slack in basis:
            shadow.append(0.0)
        else:
            shadow.append(-tableau[rows][slack])
    return solution, shadow


def assess_production(book: dict) -> dict:
    prices = _prices(book)
    energy = book["series"]["energy"][-1] / 100.0
    freight = book["series"]["freight"][-1] / 100.0
    margin = [_margin(mode, prices, energy, freight) for mode in MODES]
    matrix, limits, rows = _constraints()
    optimal, shadow = linprog_max(margin, matrix, limits)
    current = [_current_feed(mode) for mode in MODES]
    base_margin = _value(current, margin)
    best_margin = _value(optimal, margin)
    resources = {row["id"]: {"limit": limit, "shadow": price, "row": row} for row, limit, price in zip(rows, limits, shadow)}
    _usage(resources, optimal)
    projects = _prioritise(margin, matrix, limits, rows, best_margin)
    adopted = [item for item in projects if item["adopt"]]
    feeds = _flow(FEEDS, "feed", optimal, current, prices)
    products = _products(optimal, current, prices, freight)
    units = [_unit_row(unit, resources[unit["id"]]) for unit in UNITS]
    modes = [_mode_row(mode, rate, base, per_ton) for mode, rate, base, per_ton in zip(MODES, optimal, current, margin)]
    headline = _headline(adopted, modes, best_margin - base_margin)
    return {
        "title": "بهینه‌سازی برنامه‌ریزی تولید",
        "method": (
            "برنامه‌ریزی خطی حاشیه را بیشینه می‌کند. قیدها قیمت و سقف خوراک، قیمت محصول، "
            "و ظرفیت دستگاه هستند. این حل‌کننده Aspen PIMS نیست و کتاب اسی یا اختلاط بازگشتی ندارد."
        ),
        "headline": headline,
        "margin": round(best_margin, 2),
        "current_margin": round(base_margin, 2),
        "uplift": round(best_margin - base_margin, 2),
        "revenue": round(sum(item["revenue"] for item in products), 2),
        "feed_cost": round(sum(item["cost"] for item in feeds), 2),
        "modes": modes,
        "feeds": feeds,
        "products": products,
        "units": units,
        "projects": projects,
        "adopt_count": len(adopted),
    }


def _prices(book: dict) -> dict:
    series = book["series"]
    last = -1
    prices = {key: float(values[last]) for key, values in series.items()}
    for name, (source, factor) in LINKS.items():
        prices[name] = prices[source] * factor
    return prices


def _margin(mode: dict, prices: dict, energy: float, freight: float) -> float:
    revenue = 0.0
    energy_cost = 0.0
    freight_cost = 0.0
    for product, yield_ton in mode["yields"].items():
        revenue += yield_ton * prices[product]
        freight_cost += yield_ton * _freight(product) * freight
    for product, cost in mode["energy_per_product"].items():
        energy_cost += mode["yields"].get(product, 0.0) * cost * energy
    return revenue - _feed_price(mode["feed"], prices) - energy_cost - freight_cost


def _feed_price(feed_id: str, prices: dict) -> float:
    feed = next(item for item in FEEDS if item["id"] == feed_id)
    return prices[feed["series"] or feed["id"]]


def _freight(product: str) -> float:
    return next(item["freight"] for item in PRODUCTS if item["id"] == product)


def _constraints(extra: dict | None = None) -> tuple[list[list[float]], list[float], list[dict]]:
    extra = extra or {}
    rows = []
    for feed in FEEDS:
        rows.append({"id": feed["id"], "name": feed["name"], "kind": "feed", "limit": feed["limit"] + extra.get(feed["id"], 0)})
    for unit in UNITS:
        rows.append({"id": unit["id"], "name": unit["name"], "kind": "unit", "plant": unit["plant"], "limit": unit["limit"] + extra.get(unit["id"], 0)})
    matrix = []
    limits = []
    for row in rows:
        coefficients = []
        for mode in MODES:
            if row["kind"] == "feed":
                coefficients.append(1.0 if mode["feed"] == row["id"] else 0.0)
            else:
                coefficients.append(mode["loads"].get(row["id"], 0.0))
        matrix.append(coefficients)
        limits.append(row["limit"])
    return matrix, limits, rows


def _current_feed(mode: dict) -> float:
    if not mode["current_product"]:
        return 0.0
    product, tons = next(iter(mode["current_product"].items()))
    return tons / mode["yields"][product]


def _value(rates: list[float], margin: list[float]) -> float:
    return sum(rate * per_ton for rate, per_ton in zip(rates, margin))


def _usage(resources: dict, rates: list[float]) -> None:
    for resource in resources.values():
        used = 0.0
        for rate, mode in zip(rates, MODES):
            if resource["row"]["kind"] == "feed":
                used += rate if mode["feed"] == resource["row"]["id"] else 0.0
            else:
                used += rate * mode["loads"].get(resource["row"]["id"], 0.0)
        resource["used"] = used


def _prioritise(margin, matrix, limits, rows, base_margin: float) -> list[dict]:
    ranked = []
    for project in PROJECTS:
        adjusted = [limit + (project["extra"] if row["id"] == project["resource"] else 0.0) for row, limit in zip(rows, limits)]
        rates, _ = linprog_max(margin, matrix, adjusted)
        uplift = _value(rates, margin) - base_margin
        payback = None if uplift <= 1 else project["capex"] / uplift
        ranked.append(
            {
                "id": project["id"],
                "name": project["name"],
                "resource": project["resource"],
                "extra_ton": project["extra"],
                "capex": project["capex"],
                "uplift_q": round(max(uplift, 0.0), 2),
                "payback_quarters": None if payback is None else round(payback, 2),
                "adopt": payback is not None and payback <= PAYBACK_LIMIT,
            }
        )
    ranked.sort(key=lambda item: (not item["adopt"], item["payback_quarters"] if item["payback_quarters"] is not None else 10**9))
    for index, item in enumerate(ranked, start=1):
        item["rank"] = index
    return ranked


def _flow(catalog: list[dict], kind: str, optimal: list[float], current: list[float], prices: dict) -> list[dict]:
    rows = []
    for item in catalog:
        optimal_ton = 0.0
        current_ton = 0.0
        for rate, base, mode in zip(optimal, current, MODES):
            if mode[kind] != item["id"]:
                continue
            optimal_ton += rate
            current_ton += base
        price = _feed_price(item["id"], prices)
        rows.append(
            {
                "id": item["id"],
                "name": item["name"],
                "price": round(price, 2),
                "optimal_ton": round(optimal_ton, 2),
                "current_ton": round(current_ton, 2),
                "limit": item["limit"],
                "cost": round(optimal_ton * price, 2),
            }
        )
    return rows


def _products(optimal: list[float], current: list[float], prices: dict, freight_index: float) -> list[dict]:
    rows = []
    for product in PRODUCTS:
        optimal_ton = 0.0
        current_ton = 0.0
        for rate, base, mode in zip(optimal, current, MODES):
            yield_ton = mode["yields"].get(product["id"], 0.0)
            optimal_ton += rate * yield_ton
            current_ton += base * yield_ton
        price = prices[product["id"]]
        rows.append(
            {
                "id": product["id"],
                "name": product["name"],
                "price": round(price, 2),
                "optimal_ton": round(optimal_ton, 2),
                "current_ton": round(current_ton, 2),
                "revenue": round(optimal_ton * price, 2),
                "freight_per_ton": round(product["freight"] * freight_index, 2),
            }
        )
    return rows


def _unit_row(unit: dict, resource: dict) -> dict:
    used = resource["used"]
    limit = resource["limit"]
    return {
        "id": unit["id"],
        "name": unit["name"],
        "plant": unit["plant"],
        "capacity": round(limit, 2),
        "used": round(used, 2),
        "utilization": round(100 * used / limit, 1) if limit else 0,
        "binding": used >= limit - 1,
        "shadow": round(resource["shadow"], 2),
    }


def _mode_row(mode: dict, optimal: float, current: float, per_ton: float) -> dict:
    return {
        "id": mode["id"],
        "name": mode["name"],
        "plant": mode["plant"],
        "feed": mode["feed"],
        "optimal_ton": round(optimal, 2),
        "current_ton": round(current, 2),
        "margin_per_ton": round(per_ton, 2),
        "selected": optimal > 1,
    }


def _headline(adopted: list[dict], modes: list[dict], uplift: float) -> str:
    chosen = [mode["name"] for mode in modes if mode["selected"]]
    slate = "، ".join(chosen) if chosen else "هیچ حالتی حاشیه مثبت ندارد"
    if adopted:
        first = adopted[0]
        capital = (
            f"اولویت سرمایه با «{first['name']}» است؛ "
            f"هر فصل حدود {first['uplift_q']:,.0f} دلار حاشیه اضافه می‌کند و بازگشت آن {first['payback_quarters']:.1f} فصل است."
        )
    else:
        capital = "هیچ طرحی در حد ۲۰ فصل بازگشت، حاشیه برنامه را به اندازه کافی بالا نمی‌برد."
    return f"حاشیه بهینه {uplift:,.0f} دلار در فصل بالاتر از برنامه جاری است. حالت‌های فعال: {slate}. {capital}"
