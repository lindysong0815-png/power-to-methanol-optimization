
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import linprog

# 1. Load process design basis

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

with open(ROOT / "data/process_basis.json") as f:
    basis = json.load(f)

demand = basis["process"]["hydrogen_kg_h"]
methanol = basis["process"]["methanol_kg_h"]
sec = basis["electrolyzer"]["specific_energy_kwh_kg"]

max_power = basis["electrolyzer"]["maximum_power_mw"]
max_h2 = max_power * 1000 / sec

capacity = basis["storage"]["capacity_kg"]
initial = basis["storage"]["initial_inventory_kg"]
final = basis["storage"]["final_inventory_kg"]

# 2. Synthetic hourly electricity prices
# Unit: EUR/MWh

prices = np.array([
    45, 40, 35, 30, 25, 30,
    45, 70, 90, 85, 65, 50,
    35, 25, 20, 25, 40, 65,
    100, 120, 110, 85, 65, 50
], dtype=float)

n = len(prices)
hours = np.arange(n)

pd.DataFrame({
    "Hour": hours,
    "Price_EUR_MWh": prices
}).to_csv(
    ROOT / "data/electricity_prices.csv",
    index=False
)

# 3. Constant electrolysis reference

constant_h2 = np.full(n, demand)
constant_power = constant_h2 * sec / 1000
constant_cost = constant_power * prices

# 4. Linear programming formulation
# Decision variables:
# x[0:n]   = hydrogen production
# x[n:2*n] = end-of-hour inventory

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

# Terminal inventory constraint

A_eq[n, 2 * n - 1] = 1
b_eq[n] = final

bounds = (
    [(0, max_h2)] * n
    + [(0, capacity)] * n
)

solution = linprog(
    c,
    A_eq=A_eq,
    b_eq=b_eq,
    bounds=bounds,
    method="highs"
)

if not solution.success:
    raise RuntimeError(solution.message)

# 5. Extract optimized schedule

flex_h2 = solution.x[:n]
inventory = solution.x[n:]

flex_power = flex_h2 * sec / 1000
flex_cost = flex_power * prices

# 6. Verify hydrogen balance

previous_inventory = np.concatenate([
    [initial], inventory[:-1]
])

residual = (
    previous_inventory
    + flex_h2
    - demand
    - inventory
)

assert np.max(np.abs(residual)) < 1e-6
assert abs(inventory[-1] - final) < 1e-6

# 7. Economic comparison

cost_base = constant_cost.sum()
cost_flex = flex_cost.sum()

saving = cost_base - cost_flex
saving_pct = saving / cost_base * 100

daily_methanol_t = methanol * n / 1000

summary = pd.DataFrame({
    "Indicator": [
        "Hydrogen production (kg/day)",
        "Electricity consumption (MWh/day)",
        "Electricity cost (EUR/day)",
        "Electricity cost (EUR/t MeOH)",
        "Methanol production (t/day)"
    ],
    "Constant": [
        constant_h2.sum(),
        constant_power.sum(),
        cost_base,
        cost_base / daily_methanol_t,
        daily_methanol_t
    ],
    "Flexible": [
        flex_h2.sum(),
        flex_power.sum(),
        cost_flex,
        cost_flex / daily_methanol_t,
        daily_methanol_t
    ]
})

print("\n=== FLEXIBLE OPERATION RESULTS ===")
print(summary.to_string(index=False))
print(f"\nDaily saving: {saving:.2f} EUR")
print(f"Electricity cost reduction: {saving_pct:.2f}%")
print(f"Maximum balance residual: {np.max(np.abs(residual)):.3e} kg")

summary.to_csv(
    RESULTS / "flexible_operation_summary.csv",
    index=False
)

schedule = pd.DataFrame({
    "Hour": hours,
    "Price_EUR_MWh": prices,
    "Constant_H2_kg_h": constant_h2,
    "Flexible_H2_kg_h": flex_h2,
    "Storage_kg": inventory,
    "Constant_Power_MW": constant_power,
    "Flexible_Power_MW": flex_power,
    "Constant_Cost_EUR": constant_cost,
    "Flexible_Cost_EUR": flex_cost
})

schedule.to_csv(
    RESULTS / "hourly_operation.csv",
    index=False
)

# 8. Scientific visualization

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})

fig, ax = plt.subplots(figsize=(9, 3.5))
ax.step(hours, prices, where="mid", color="black")
ax.set_xlabel("Hour")
ax.set_ylabel("Electricity price (EUR/MWh)")
fig.tight_layout()
fig.savefig(
    RESULTS / "electricity_price.png", dpi=300
)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4))
ax.step(hours, flex_power, where="mid",
        color="#376D89", label="Flexible")
ax.plot(hours, constant_power, "--",
        color="black", label="Constant")
ax.set_xlabel("Hour")
ax.set_ylabel("Electrolyzer power (MW)")
ax.set_ylim(bottom=0)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(
    RESULTS / "electrolyzer_schedule.png", dpi=300
)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4))
ax.step(
    np.arange(n + 1),
    np.concatenate([[initial], inventory]),
    where="post",
    color="#376D89"
)
ax.axhline(capacity, linestyle="--",
           color="gray", label="Storage capacity")
ax.set_xlabel("Hour")
ax.set_ylabel("Hydrogen inventory (kg)")
ax.set_ylim(bottom=0)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(
    RESULTS / "hydrogen_inventory.png", dpi=300
)
plt.close(fig)

print("\nResults exported to:", RESULTS)
