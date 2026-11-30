
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import linprog

# 1. Load process and economic basis

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

with open(ROOT / "data/process_basis.json") as f:
    basis = json.load(f)

prices = pd.read_csv(
    ROOT / "data/electricity_prices.csv"
)["Price_EUR_MWh"].to_numpy()

demand = basis["process"]["hydrogen_kg_h"]
sec = basis["electrolyzer"]["specific_energy_kwh_kg"]
hours = basis["process"]["operating_hours_y"]
production = basis["process"]["methanol_kg_h"] * hours / 1000

eco = basis["economics"]
hi = basis["heat_integration"]

r = eco["discount_rate"]
life = eco["project_lifetime_y"]

crf = r * (1 + r)**life / ((1 + r)**life - 1)

n = len(prices)

# 2. Define sensitivity ranges

storage_values = [0, 250, 500, 1000, 1500, 2000]
power_values = [10, 12.5, 15, 17.5, 20]

baseline_daily_cost = np.sum(
    demand * sec / 1000 * prices
)

baseline_annual_cost = (
    baseline_daily_cost * hours / n
)

# 3. Linear programming model

def optimize(power_mw, storage_kg):

    max_h2 = power_mw * 1000 / sec

    initial = storage_kg * 0.5
    final = initial

    c = np.concatenate([
        prices * sec / 1000,
        np.zeros(n)
    ])

    A_eq = np.zeros((n + 1, 2 * n))
    b_eq = np.zeros(n + 1)

    for t in range(n):

        A_eq[t, t] = 1
        A_eq[t, n + t] = -1

        if t == 0:
            b_eq[t] = demand - initial
        else:
            A_eq[t, n + t - 1] = 1
            b_eq[t] = demand

    A_eq[n, 2*n - 1] = 1
    b_eq[n] = final

    bounds = (
        [(0, max_h2)] * n
        + [(0, storage_kg)] * n
    )

    result = linprog(
        c,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs"
    )

    if not result.success:
        return np.nan

    return result.fun

# 4. Annual cost basis

annual_capex = eco["reference_capex_eur"] * crf

annual_co2 = (
    basis["process"]["co2_kg_h"]
    * hours / 1000
    * eco["co2_price_eur_t"]
)

utility_before = hours / 1000 * (
    hi["gross_heating_kw"]
    * eco["heating_price_eur_mwh"]
    + hi["gross_cooling_kw"]
    * eco["cooling_price_eur_mwh"]
)

utility_after = hours / 1000 * (
    hi["minimum_heating_kw"]
    * eco["heating_price_eur_mwh"]
    + hi["minimum_cooling_kw"]
    * eco["cooling_price_eur_mwh"]
)

thermal_saving = utility_before - utility_after

# 5. Run all sensitivity cases

records = []

for power in power_values:
    for storage in storage_values:

        daily_cost = optimize(power, storage)
        annual_cost = daily_cost * hours / n

        annual_saving = (
            baseline_annual_cost - annual_cost
        )

        reduction = (
            1 - daily_cost / baseline_daily_cost
        ) * 100

        lcom = (
            annual_capex
            + eco["fixed_opex_eur_y"]
            + annual_co2
            + utility_after
            + annual_cost
        ) / production

        # Maximum incremental investment supported
        # by annual operating cost savings.

        flexibility_capex_limit = annual_saving / crf

        combined_capex_limit = (
            annual_saving + thermal_saving
        ) / crf

        records.append({
            "Electrolyzer_MW": power,
            "Storage_kg": storage,
            "Electricity_cost_EUR_day": daily_cost,
            "Electricity_reduction_pct": reduction,
            "Annual_electricity_saving_EUR": annual_saving,
            "LCOM_EUR_t": lcom,
            "Flexibility_CAPEX_limit_EUR":
                flexibility_capex_limit,
            "Combined_CAPEX_limit_EUR":
                combined_capex_limit
        })

df = pd.DataFrame(records)

df.to_csv(
    RESULTS / "integrated_sensitivity.csv",
    index=False
)

print("\n=== INTEGRATED SENSITIVITY ANALYSIS ===")
print(df.round(2).to_string(index=False))

# 6. Generate sensitivity heatmaps

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})

def heatmap(column, title, label, filename, cmap):

    table = df.pivot(
        index="Electrolyzer_MW",
        columns="Storage_kg",
        values=column
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    image = ax.imshow(
        table.values,
        aspect="auto",
        cmap=cmap
    )

    ax.set_xticks(range(len(table.columns)))
    ax.set_xticklabels(table.columns)

    ax.set_yticks(range(len(table.index)))
    ax.set_yticklabels(table.index)

    ax.set_xlabel("Hydrogen storage capacity (kg)")
    ax.set_ylabel("Electrolyzer capacity (MW)")
    ax.set_title(title)

    for i in range(len(table.index)):
        for j in range(len(table.columns)):

            value = table.values[i, j]

            if np.isfinite(value):
                ax.text(
                    j, i, f"{value:.1f}",
                    ha="center",
                    va="center",
                    fontsize=9
                )

    fig.colorbar(image, ax=ax, label=label)

    fig.tight_layout()
    fig.savefig(RESULTS / filename, dpi=300)
    plt.close(fig)

heatmap(
    "Electricity_reduction_pct",
    "Electricity Cost Reduction",
    "Reduction (%)",
    "electricity_sensitivity.png",
    "Blues"
)

heatmap(
    "LCOM_EUR_t",
    "Levelized Cost of Methanol",
    "EUR/t MeOH",
    "lcom_sensitivity.png",
    "Blues_r"
)

df["CAPEX_limit_MEUR"] = (
    df["Flexibility_CAPEX_limit_EUR"] / 1e6
)

heatmap(
    "CAPEX_limit_MEUR",
    "Break-even Incremental Investment",
    "Million EUR",
    "investment_sensitivity.png",
    "Blues"
)

# 7. Reference case validation

reference = df[
    (df["Electrolyzer_MW"] == 15)
    & (df["Storage_kg"] == 1000)
]

print("\n=== REFERENCE CASE ===")
print(reference.round(3).to_string(index=False))

print("\n=== HEAT INTEGRATION INVESTMENT LIMIT ===")
print(
    f"Annual utility saving: "
    f"{thermal_saving:,.2f} EUR/y"
)

print(
    f"Break-even additional CAPEX: "
    f"{thermal_saving/crf/1e6:.3f} million EUR"
)

print("\nResults exported to:", RESULTS)
