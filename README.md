# Power-to-Methanol | Computational Research Demonstration

## Scope
Four original Python research scripts, three input files, and the original exported results from the user-run project. The scripts and original outputs are preserved byte-for-byte; Windows archive separators have been normalized. The Aspen backups are separate model inputs, not Python code.

## Workflow
1. `models/heat_integration.py`: OpenPinch heat targeting, 5–20 °C sweep, composite curves and GCC.
2. `models/flexible_operation.py`: synthetic daily electricity prices, hourly hydrogen storage balance and linear programming dispatch.
3. `models/compare_scenarios.py`: four-scenario screening TEA and LCOM.
4. `models/sensitivity_analysis.py`: 30 capacity cases and break-even incremental investment.

## Run (Windows / Anaconda Prompt)
```cmd
conda activate openpinch
python -m pip install -r requirements.txt
run_all.cmd
```
Alternatively execute the four scripts in the order above. Run from a writable extracted folder. Existing results will be overwritten. OpenPinch 0.9.3 was reported by the original runtime; other exact package versions are not fully recorded and are not pinned here. The original scripts were syntax-checked during packaging, not rerun here.

## Reference results
At 10 °C: heat recovery 1625.92 kW; external heating 102.24 kW; cooling 932.92 kW. Daily electricity cost: EUR 13,162.50 constant and EUR 9,250.00 flexible. S1/S4 LCOM: EUR 1803.27/1528.61 per tonne. Reference capacity: 15 MW and 1000 kg hydrogen storage.

## Limitations
Synthetic electricity prices repeated for annualization; equilibrium Aspen synthesis; simplified thermal streams and theoretical heat recovery; fixed illustrative CAPEX; compression, degradation, incremental investment and mechanical design not fully modeled. `process_basis.json` contains manually transferred Aspen/OpenPinch results, not a live coupling. `flexible_operation.py` overwrites `data/electricity_prices.csv` with its built-in synthetic series. The sensitivity investment thresholds are not actual equipment quotations. The supplementary HEN illustration is conceptual, not a validated detailed exchanger design.

## Supplementary material
`aspen/`: three supplied Aspen backups (requires compatible licensed Aspen Plus). `report/`: Rev03 LaTeX source, final PDF, original calculation appendices, and report-only plotting helper. Report construction scripts used during drafting are not core research models. The final PDF includes appended calculation PDFs and table-title overlays; compiling the main TeX alone does not recreate those overlays. No proprietary training slides are included. Review the appendix's internal method-reference note and Aspen files for disclosure permission before external distribution.
