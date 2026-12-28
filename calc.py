import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data.json"

with DATA_PATH.open(encoding="utf-8") as f:
    DATA = json.load(f)


def net_certificates_per_tonne(year):
    """Calculate the net CBAM certificates required per tonne for a given year."""
    constants = DATA.get("constants")
    if not isinstance(constants, dict):
        raise ValueError("Missing 'constants' section in data.json.")

    year_key = str(year)

    india_entry = constants.get("india_default_total")
    if not isinstance(india_entry, dict) or india_entry.get("value") is None:
        raise ValueError("Missing or null value for 'india_default_total'.")
    india_default_total = india_entry["value"]

    markup_entry = constants.get("markup")
    if not isinstance(markup_entry, dict) or not isinstance(markup_entry.get("value"), dict):
        raise ValueError("Missing or invalid 'markup' section in data.json.")
    markup_value = markup_entry["value"].get(year_key)
    if markup_value is None:
        raise ValueError(f"Missing or null value for 'markup[{year_key}]'.")

    cbam_factor_entry = constants.get("cbam_factor")
    if not isinstance(cbam_factor_entry, dict) or not isinstance(cbam_factor_entry.get("value"), dict):
        raise ValueError("Missing or invalid 'cbam_factor' section in data.json.")
    cbam_factor_value = cbam_factor_entry["value"].get(year_key)
    if cbam_factor_value is None:
        raise ValueError(f"Missing or null value for 'cbam_factor[{year_key}]'.")

    cscf_entry = constants.get("cscf")
    if not isinstance(cscf_entry, dict) or not isinstance(cscf_entry.get("value"), dict):
        raise ValueError("Missing or invalid 'cscf' section in data.json.")
    cscf_value = cscf_entry["value"].get(year_key)
    if cscf_value is None:
        raise ValueError(f"Missing or null value for 'cscf[{year_key}]'.")

    benchmark_entry = constants.get("benchmark_route_C_column_B")
    if not isinstance(benchmark_entry, dict) or benchmark_entry.get("value") is None:
        raise ValueError("Missing or null value for 'benchmark_route_C_column_B'.")
    benchmark_value = benchmark_entry["value"]

    # Increase India's default emissions value by the EU percentage markup for the given year.
    marked_up_default = india_default_total * (1 + markup_value)

    # Calculate the free-allocation deduction by scaling the route C benchmark by the CBAM factor and CSCF for that year.
    free_allocation_adjustment = cbam_factor_value * cscf_value * benchmark_value

    # Subtract the free-allocation deduction from the marked-up default emissions to get net certificates needed per tonne.
    net = marked_up_default - free_allocation_adjustment

    inputs_used = [
        {
            "name": "india_default_total",
            "value": india_default_total,
            "source": india_entry.get("source"),
            "verified": india_entry.get("verified"),
            "note": india_entry.get("note"),
        },
        {
            "name": f"markup[{year_key}]",
            "value": markup_value,
            "source": markup_entry.get("source"),
            "verified": markup_entry.get("verified"),
            "note": markup_entry.get("note"),
        },
        {
            "name": f"cbam_factor[{year_key}]",
            "value": cbam_factor_value,
            "source": cbam_factor_entry.get("source"),
            "verified": cbam_factor_entry.get("verified"),
            "note": cbam_factor_entry.get("note"),
        },
        {
            "name": f"cscf[{year_key}]",
            "value": cscf_value,
            "source": cscf_entry.get("source"),
            "verified": cscf_entry.get("verified"),
            "note": cscf_entry.get("note"),
        },
        {
            "name": "benchmark_route_C_column_B",
            "value": benchmark_value,
            "source": benchmark_entry.get("source"),
            "verified": benchmark_entry.get("verified"),
            "note": benchmark_entry.get("note"),
        },
    ]

    return {
        "marked_up_default": marked_up_default,
        "free_allocation_adjustment": free_allocation_adjustment,
        "net": net,
        "inputs_used": inputs_used,
    }


def cost_per_tonne(year, quarter):
    """Calculate the CBAM cost in EUR per tonne for a given year and quarter."""
    constants = DATA.get("constants")
    if not isinstance(constants, dict):
        raise ValueError("Missing 'constants' section in data.json.")

    quarter_key = f"{year}-{quarter}"

    prices = constants.get("certificate_price_eur")
    if not isinstance(prices, dict):
        raise ValueError("Missing or invalid 'certificate_price_eur' section in data.json.")

    price_entry = prices.get(quarter_key)
    if not isinstance(price_entry, dict) or price_entry.get("value") is None:
        raise ValueError(f"Missing or null value for 'certificate_price_eur[{quarter_key}]'.")
    price_value = price_entry["value"]

    result = net_certificates_per_tonne(year)

    # Multiply the net certificates required per tonne by the certificate price (EUR) for the given quarter.
    cost = result["net"] * price_value

    inputs_used = list(result["inputs_used"])
    inputs_used.append(
        {
            "name": f"certificate_price_eur[{quarter_key}]",
            "value": price_value,
            "source": price_entry.get("source"),
            "verified": price_entry.get("verified"),
            "note": price_entry.get("note"),
        }
    )

    return {
        "cost_per_tonne_eur": cost,
        "marked_up_default": result["marked_up_default"],
        "free_allocation_adjustment": result["free_allocation_adjustment"],
        "net": result["net"],
        "inputs_used": inputs_used,
    }