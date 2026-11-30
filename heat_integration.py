
from pathlib import Path
import pandas as pd
from OpenPinch import PinchProblem

# ==================================================
# 1. PROJECT SETTINGS
# ==================================================

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"

RESULTS.mkdir(exist_ok=True)

DT_MIN_VALUES = [5, 10, 15, 20]
BASE_DT_MIN = 10

# Narrow temperature interval for isothermal loads.
# Used as a numerical approximation.
EPSILON = 0.001

# ==================================================
# 2. LOAD ASPEN DATA
# ==================================================

df = pd.read_csv(DATA / "heat_streams.csv")

heating = df.loc[df["Type"] == "Cold", "Q_kW"].sum()
cooling = df.loc[df["Type"] == "Hot", "Q_kW"].sum()

print("\n=== ASPEN THERMAL BASIS ===")
print(df.to_string(index=False))

print(f"\nGross heating: {heating:.3f} kW")
print(f"Gross cooling: {cooling:.3f} kW")

# ==================================================
# 3. CONVERT INPUT TO OPENPINCH FORMAT
# ==================================================

def create_problem(dt_min):

    streams = []

    for _, row in df.iterrows():

        ts = float(row["Ts_C"])
        tt = float(row["Tt_C"])
        duty = float(row["Q_kW"])
        stream_type = row["Type"]

        # Approximate isothermal heat loads using
        # a narrow symmetric temperature interval.

        if abs(ts - tt) < 1e-8:

            temperature = ts

            if stream_type == "Hot":
                ts = temperature + EPSILON / 2
                tt = temperature - EPSILON / 2

            else:
                ts = temperature - EPSILON / 2
                tt = temperature + EPSILON / 2

        streams.append({
            "name": str(row["Name"]),
            "zone": "Process",
            "t_supply": ts,
            "t_target": tt,
            "heat_flow": duty,
            "dt_cont": dt_min / 2,
        })

    problem = PinchProblem(
        {
            "streams": streams,
            "utilities": [],
        },
        project_name=f"P2M_DTmin_{dt_min}"
    )

    return problem

# ==================================================
# 4. HEAT INTEGRATION TARGETING
# ==================================================

summaries = []

for dt_min in DT_MIN_VALUES:

    print(f"\n=== DTmin = {dt_min} degC ===")

    problem = create_problem(dt_min)

    problem.validate()
    problem.target.all_heat_integration()

    summary = problem.summary_frame()

    print(summary.to_string())

    summary["DTmin_C"] = dt_min

    summaries.append(summary)

    summary.to_csv(
        RESULTS / f"pinch_DTmin_{dt_min}.csv",
        index=True
    )

    # ==============================================
    # 5. COMPOSITE CURVES AND GCC
    # ==============================================

    if dt_min == BASE_DT_MIN:

        try:
            cc = problem.plot.composite_curve()
            gcc = problem.plot.grand_composite_curve()

            cc.write_html(
                str(RESULTS / "composite_curves.html")
            )

            gcc.write_html(
                str(RESULTS / "grand_composite_curve.html")
            )

            print("Composite curves exported.")
            print("Grand composite curve exported.")

        except Exception as error:

            print("Plot export error:", error)

# ==================================================
# 6. EXPORT SENSITIVITY RESULTS
# ==================================================

results = pd.concat(summaries, ignore_index=True)

results.to_csv(
    RESULTS / "pinch_sensitivity.csv",
    index=False
)

print("\n=== ANALYSIS COMPLETED ===")
print(results.to_string(index=False))

print(f"\nResults directory: {RESULTS}")
