from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

# ==================================================
# 1. LOAD INPUT DATA
# ==================================================

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

with open(DATA / "process_basis.json", "r", encoding="utf-8") as f:
    basis = json.load(f)

flex = pd.read_csv(RESULTS / "flexible_operation_summary.csv")

# ==================================================
# 2. EXTRACT BASIS
# ==================================================

operating_hours = basis["process"]["operating_hours_y"]
methanol_kg_h = basis["process"]["methanol_kg_h"]
methanol_t_y = methanol_kg_h * operating_hours / 1000

co2_kg_h = basis["process"]["co2_kg_h"]
co2_price = basis["economics"]["co2_price_eur_t"]

gross_heating_kw = basis["heat_integration"]["gross_heating_kw"]
gross_cooling_kw = basis["heat_integration"]["gross_cooling_kw"]
min_heating_kw = basis["heat_integration"]["minimum_heating_kw"]
min_cooling_kw = basis["heat_integration"]["minimum_cooling_kw"]

heating_price = basis["economics"]["heating_price_eur_mwh"]
cooling_price = basis["economics"]["cooling_price_eur_mwh"]

fixed_opex = basis["economics"]["fixed_opex_eur_y"]
capex = basis["economics"]["reference_capex_eur"]
discount_rate = basis["economics"]["discount_rate"]
lifetime = basis["economics"]["project_lifetime_y"]

# ==================================================
# 3. ANNUALIZE ELECTRICITY COST
# ==================================================

def get_value(df, label, column):
    return float(df.loc[df["Indicator"] == label, column].iloc[0])

elec_const_day = get_value(flex, "Electricity cost (EUR/day)", "Constant")
elec_flex_day = get_value(flex, "Electricity cost (EUR/day)", "Flexible")

days_per_year = operating_hours / 24

elec_const_y = elec_const_day * days_per_year
elec_flex_y = elec_flex_day * days_per_year

# ==================================================
# 4. COST FUNCTIONS
# ==================================================

def annual_utility_cost(heating_kw, cooling_kw):
    heating_mwh_y = heating_kw * operating_hours / 1000
    cooling_mwh_y = cooling_kw * operating_hours / 1000
    return heating_mwh_y * heating_price + cooling_mwh_y * cooling_price

def annual_co2_cost():
    co2_t_y = co2_kg_h * operating_hours / 1000
    return co2_t_y * co2_price

def capital_recovery_factor(i, n):
    return i * (1 + i) ** n / ((1 + i) ** n - 1)

crf = capital_recovery_factor(discount_rate, lifetime)
annualized_capex = capex * crf
annual_co2 = annual_co2_cost()

# ==================================================
# 5. DEFINE SCENARIOS
# ==================================================

scenarios = [
    {"Scenario": "S1", "HeatIntegration": "No",  "FlexibleOperation": "No"},
    {"Scenario": "S2", "HeatIntegration": "Yes", "FlexibleOperation": "No"},
    {"Scenario": "S3", "HeatIntegration": "No",  "FlexibleOperation": "Yes"},
    {"Scenario": "S4", "HeatIntegration": "Yes", "FlexibleOperation": "Yes"},
]

records = []

for s in scenarios:

    if s["FlexibleOperation"] == "Yes":
        electricity_cost = elec_flex_y
    else:
        electricity_cost = elec_const_y

    if s["HeatIntegration"] == "Yes":
        utility_cost = annual_utility_cost(min_heating_kw, min_cooling_kw)
        heating_kw = min_heating_kw
        cooling_kw = min_cooling_kw
    else:
        utility_cost = annual_utility_cost(gross_heating_kw, gross_cooling_kw)
        heating_kw = gross_heating_kw
        cooling_kw = gross_cooling_kw

    total_annual_cost = (
        annualized_capex
        + fixed_opex
        + annual_co2
        + electricity_cost
        + utility_cost
    )

    lcom = total_annual_cost / methanol_t_y

    records.append({
        "Scenario": s["Scenario"],
        "HeatIntegration": s["HeatIntegration"],
        "FlexibleOperation": s["FlexibleOperation"],
        "Methanol_t_y": methanol_t_y,
        "ElectricityCost_EUR_y": electricity_cost,
        "UtilityCost_EUR_y": utility_cost,
        "CO2Cost_EUR_y": annual_co2,
        "FixedOPEX_EUR_y": fixed_opex,
        "AnnualizedCAPEX_EUR_y": annualized_capex,
        "TotalAnnualCost_EUR_y": total_annual_cost,
        "LCOM_EUR_t": lcom,
        "Heating_kW": heating_kw,
        "Cooling_kW": cooling_kw
    })

df = pd.DataFrame(records)

# Savings relative to S1
base_cost = df.loc[df["Scenario"] == "S1", "TotalAnnualCost_EUR_y"].iloc[0]
base_lcom = df.loc[df["Scenario"] == "S1", "LCOM_EUR_t"].iloc[0]

df["AnnualSaving_vs_S1_EUR_y"] = base_cost - df["TotalAnnualCost_EUR_y"]
df["LCOM_Reduction_vs_S1_EUR_t"] = base_lcom - df["LCOM_EUR_t"]

# ==================================================
# 6. EXPORT RESULTS
# ==================================================

df.to_csv(RESULTS / "scenario_comparison.csv", index=False)

summary_cols = [
    "Scenario",
    "HeatIntegration",
    "FlexibleOperation",
    "ElectricityCost_EUR_y",
    "UtilityCost_EUR_y",
    "TotalAnnualCost_EUR_y",
    "LCOM_EUR_t",
    "AnnualSaving_vs_S1_EUR_y"
]

print("\n=== SCENARIO COMPARISON ===")
print(df[summary_cols].to_string(index=False))

# ==================================================
# 7. PLOTS
# ==================================================

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})

# LCOM plot
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(df["Scenario"], df["LCOM_EUR_t"])
ax.set_xlabel("Scenario")
ax.set_ylabel("LCOM (EUR/t MeOH)")
fig.tight_layout()
fig.savefig(RESULTS / "scenario_lcom.png", dpi=300)
plt.close(fig)

# Annual cost plot
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(df["Scenario"], df["TotalAnnualCost_EUR_y"] / 1e6)
ax.set_xlabel("Scenario")
ax.set_ylabel("Total annual cost (million EUR/y)")
fig.tight_layout()
fig.savefig(RESULTS / "scenario_total_cost.png", dpi=300)
plt.close(fig)

print("\nResults exported to:", RESULTS)