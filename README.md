# Retail Pricing & Reference Price Erosion — Agent-Based Model (ABM)

An Agent-Based Model built in Python with **Mesa** to examine how promotional pricing strategies shape cumulative net margin, stock turnover, inventory holding costs, and consumer reference price erosion over a 180-day horizon.

## Economic Intuition

In retail—particularly where brand positioning and perceived value matter—frequent discounting can increase short-term unit sales while gradually eroding consumers' **reference price** (`ref_price`). Once reference prices drop, selling at the base price (`50.00€`) triggers stronger perceived losses under **Prospect Theory** ($\lambda = 1.25$), reducing full-margin sales while daily holding costs continue to accrue on remaining inventory.

## Model Architecture

- **`src/agents.py` (`ConsumerAgent`)**:
  - Models heterogeneous consumer valuation (`val`), reference price memory (`ref_price`), adaptive updating (`alpha`), patience (`patience`), and purchase cooldowns (`cooldown_days`).
  - Applies Prospect Theory asymmetry ($\lambda = 1.25$ for losses relative to `ref_price`) alongside net surplus, patience waiting logic, and cooldown constraints.
- **`src/model.py` (`RetailModel`)**:
  - Simulates `180` days by default with `500` consumers, base price `50.00€`, unit cost `20.00€`, daily restocking, inventory holding costs (`holding_cost`), and promotional windows (`promo_frequency`, `promo_duration`, `discount_factor`, or explicit `promo_days`).
  - Records `Margin`, `Sales`, `Stock`, and `AvgRefPrice` via `mesa.DataCollector` with reproducible seeding (`rng`).
- **`src/experiments.py`**:
  - Runs 30-run **Monte Carlo** experiments across scenarios (`No Discounts`, `Promo Every 15 Days`, `Promo Every 45 Days`), computes mean trajectories and standard deviation bands, plots cumulative net margin above average reference price evolution, and saves the output to `results/monte_carlo_results.png`.

## Monte Carlo Results

![Monte Carlo Simulation Results](results/monte_carlo_results.png)

## Setup & Reproduction

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m src.experiments