from pathlib import Path

from matplotlib import pyplot as plt
from plot_welfare_vs_lambda import LAMBDAS, SENSORS, load_welfare


def plot_welfare(welfare_by_group):
    styles = (
        (0, "BR (λ = 0)", "#0072B2", "o"),
        (LAMBDAS[1], "ABRA (λ = 0.05)", "#D55E00", "s"),
        (LAMBDAS[3], "ABRA (λ = 0.20)", "#009E73", "^"),
        (1, "ABRA (λ = 1)", "#7B3294", "D"),
    )
    figure, panels = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)

    for panel, action_count in zip(panels, (2, 3)):
        for value, label, color, marker in styles:
            percentages = [
                100 * welfare_by_group[sensors, action_count, value]
                for sensors in SENSORS
            ]
            panel.plot(SENSORS, percentages, label=label, color=color, marker=marker, markersize=4)

        panel.set_xticks(SENSORS)
        panel.set_xlabel("Number of sensors")
        panel.set_title(f"{action_count} actions per sensor")
        panel.grid(axis="y", alpha=0.25)
        panel.set_axisbelow(True)

    panels[0].set_ylabel("Mean normalized welfare (%)")
    handles, labels = panels[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", ncol=4, frameon=False)
    figure.tight_layout(rect=(0, 0.10, 1, 1))
    return figure


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    welfare = load_welfare(project / "results" / "game_metrics.csv")
    figure = plot_welfare(welfare)
    output = project / "figures" / "welfare_vs_sensors.png"
    figure.savefig(output, dpi=300)
    plt.close(figure)
