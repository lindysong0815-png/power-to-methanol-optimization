
# Power-to-Methanol Optimization

**Integrated Process Simulation, Heat Recovery, Flexible Operation and Techno-Economic Assessment**

An independent computational research project connecting chemical process engineering with energy system optimization.

## 1. Research Overview

This project investigates the integration of steady-state methanol production, process heat recovery, flexible hydrogen production, and techno-economic optimization.

The computational framework combines Aspen Plus, OpenPinch, and Python-based mathematical optimization.

## 2. Process Flowsheet

![Aspen Process Flowsheet](figures/aspen_pfd.png)

The process includes:

- CO2 hydrogenation and methanol synthesis
- High-pressure separation and gas recycling
- Low-pressure degassing
- Methanol purification by distillation
- Preliminary equipment sizing
- Process heat integration

## 3. Research Methodology

```mermaid
flowchart TD
    A[Aspen Plus Simulation] --> B[Mass and Energy Balances]
    B --> C[Preliminary Equipment Design]
    B --> D[OpenPinch Heat Integration]
    C --> E[Process Design Basis]
    D --> E
    E --> F[Flexible Operation Optimization]
    F --> G[Techno-Economic Assessment]
    G --> H[Capacity Sensitivity Analysis]
    H --> I[Investment Trade-offs]
```

## 4. Key Results

| Research Indicator | Result |
|---|---:|
| Pure methanol production | 859.93 kg/h |
| Methanol purity | 99.86 wt% |
| Maximum heat recovery target | 1.626 MW |
| External heating reduction target | 94.08% |
| Electricity purchasing cost reduction | 29.72% |
| Reference LCOM | 1,803.27 EUR/t |
| Integrated LCOM | 1,528.61 EUR/t |
| Potential LCOM reduction | 15.23% |
| Capacity sensitivity cases | 30 |

All economic results are based on illustrative assumptions and a synthetic electricity price profile.

## 5. Heat Integration

### Composite Curves

![Composite Curves](results/cc.png)

### Grand Composite Curve

![Grand Composite Curve](results/gcc.png)

### Conceptual Heat Exchanger Network

![Heat Exchanger Network](results/hen.png)

### Minimum Temperature Approach Sensitivity

![Pinch Sensitivity](results/pinch_sweep.png)

## 6. Flexible Operation Optimization

Hydrogen production is optimized against hourly electricity prices while maintaining constant methanol production.

The optimization model uses linear programming with hydrogen inventory constraints, electrolyzer capacity limits, and terminal storage conditions.

### Electricity Price Profile

![Electricity Price](results/electricity_price.png)

### Electrolyzer Operating Schedule

![Electrolyzer Schedule](results/electrolyzer_schedule.png)

### Hydrogen Storage Inventory

![Hydrogen Inventory](results/hydrogen_inventory.png)

## 7. Techno-Economic Assessment

Four operating scenarios are investigated.

| Scenario | Heat Integration | Flexible Operation |
|---|---|---|
| S1 - Reference | No | No |
| S2 - Thermal Integration | Yes | No |
| S3 - Flexible Operation | No | Yes |
| S4 - Integrated System | Yes | Yes |

![LCOM Comparison](results/scenario_lcom.png)

![Annual Cost Comparison](results/scenario_total_cost.png)

## 8. Capacity Sensitivity Analysis

Thirty combinations of electrolyzer capacity and hydrogen storage capacity are evaluated.

### Electricity Cost Reduction

![Electricity Sensitivity](results/electricity_sensitivity.png)

### Levelized Cost of Methanol

![LCOM Sensitivity](results/lcom_sensitivity.png)

### Break-even Incremental Investment

![Investment Sensitivity](results/investment_sensitivity.png)

## 9. Repository Structure

```text
power-to-methanol-optimization/
|
|-- data/
|   |-- electricity_prices.csv
|   |-- heat_streams.csv
|   `-- process_basis.json
|
|-- models/
|   |-- heat_integration.py
|   |-- flexible_operation.py
|   |-- compare_scenarios.py
|   `-- sensitivity_analysis.py
|
|-- figures/
|   `-- aspen_pfd.png
|
|-- results/
|   `-- Computational results and figures
|
|-- requirements.txt
|-- run_all.cmd
`-- README.md
```

## 10. Reproducibility

### Software

- Aspen Plus
- Python
- OpenPinch 0.9.3
- NumPy
- Pandas
- SciPy / HiGHS
- Matplotlib
- Plotly

### Installation

```bash
pip install -r requirements.txt
```

### Execution

Run the following scripts from the repository root:

```bash
python models/heat_integration.py
python models/flexible_operation.py
python models/compare_scenarios.py
python models/sensitivity_analysis.py
```

The Python workflow uses exported process data. Aspen Plus is not required to reproduce the Python optimization results.

The Aspen and Python models are connected through manually transferred CSV and JSON data rather than a live software interface.

## 11. Research Scope and Limitations

This project is a screening-level computational research demonstration rather than a detailed industrial engineering design.

The following aspects remain outside the current scope:

- Mechanical equipment design
- Detailed reaction kinetics and catalyst modelling
- Detailed heat exchanger design and costing
- Compressor sizing and compression energy
- Dynamic methanol synthesis modelling
- Electrolyzer degradation and part-load efficiency
- Detailed equipment-level CAPEX estimation
- Incremental storage and electrolyzer investment costing
- P&ID development and HAZOP
- Life cycle assessment

Heat recovery results represent thermodynamic targets rather than guaranteed industrial performance.

Economic results are conditional on synthetic electricity prices, illustrative capital costs, and simplified operating assumptions.

The lowest calculated LCOM does not necessarily represent the economically optimal equipment configuration.

## 12. Future Research

Potential extensions include:

- Real electricity market data
- Annual hourly optimization
- Dynamic process simulation
- Equipment-level economic modelling
- Integrated process and energy system optimization
- Uncertainty analysis
- Life cycle assessment

## 13. Research Context

Related published research:

- Gelten et al. (2026). Power-to-methanol:
  Techno-economic analysis of a regional,
  decentral case-study.
  Fuel, 405, 136528.
  https://doi.org/10.1016/j.fuel.2025.136528

- Maack et al. (2026). Dynamic techno-economic
  assessment of carbon capture and utilisation
  for E-methanol production integrated in a
  local Danish energy system.
  Energy, 364, 142472.
  https://doi.org/10.1016/j.energy.2026.142472

This project is an independent research demonstration,
not a direct reproduction of either publication.

---

**Research Portfolio | Chemical Engineering | 2026**
