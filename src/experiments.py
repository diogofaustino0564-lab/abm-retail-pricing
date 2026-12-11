from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from .model import RetailModel


def run_monte_carlo(n_agents=500, days=180, n_runs=30, base_seed=42):
    scenarios = [
        (0, "Sem Descontos"),
        (15, "Desconto a cada 15 dias"),
        (45, "Desconto a cada 45 dias"),
    ]

    fig, (ax_margin, ax_ref) = plt.subplots(
        2, 1, figsize=(10, 8), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )
    days_axis = np.arange(1, days + 1)

    for s_idx, (freq, label) in enumerate(scenarios):
        all_margins = []
        all_ref_prices = []
        final_margins = []

        for run in range(n_runs):
            seed = base_seed + s_idx * 1000 + run
            model = RetailModel(
                n_agents=n_agents,
                promo_frequency=freq,
                seed=seed,
            )

            for _ in range(days):
                model.step()

            df = model.datacollector.get_model_vars_dataframe()
            all_margins.append(df["Margin"].to_numpy())
            all_ref_prices.append(df["AvgRefPrice"].to_numpy())
            final_margins.append(model.total_margin)

        margin_matrix = np.array(all_margins)
        mean_margin = margin_matrix.mean(axis=0)
        std_margin = margin_matrix.std(axis=0)

        ref_matrix = np.array(all_ref_prices)
        mean_ref = ref_matrix.mean(axis=0)

        mean_final = np.mean(final_margins)
        std_final = np.std(final_margins)

        line, = ax_margin.plot(
            days_axis,
            mean_margin,
            label=f"{label} — Média: {mean_final:,.0f}€ (±{std_final:,.0f}€)",
        )
        ax_margin.fill_between(
            days_axis,
            mean_margin - std_margin,
            mean_margin + std_margin,
            color=line.get_color(),
            alpha=0.15,
        )

        ax_ref.plot(
            days_axis,
            mean_ref,
            color=line.get_color(),
            label=label,
        )

    ax_margin.set_title(
        f"Simulação de Monte Carlo ({n_runs} corridas, {days} dias, {n_agents} agentes)"
    )
    ax_margin.set_ylabel("Margem Acumulada (€)")
    ax_margin.legend()
    ax_margin.grid(True, alpha=0.3)

    ax_ref.set_xlabel("Dias")
    ax_ref.set_ylabel("Preço de Referência (€)")
    ax_ref.legend(loc="lower left")
    ax_ref.grid(True, alpha=0.3)

    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "monte_carlo_results.png"

    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.show()


if __name__ == "__main__":
    run_monte_carlo()