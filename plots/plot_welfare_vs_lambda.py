import csv
from itertools import product
from math import isfinite
from pathlib import Path
from statistics import mean

from matplotlib import pyplot as plt


SENSORS = (3, 4, 5, 6)
ACTION_COUNTS = (2, 3)
LAMBDAS = (0, 0.05, 0.10, 0.20, 0.50, 1)
TICK_LABELS = ("0 (BR)", "0.05", "0.10", "0.20", "0.50", "1")


def load_welfare(path):
    scores = {}
    with path.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            group = (int(row["sensors"]), int(row["actions"]), float(row["tolerance"]))
            seed = int(row["seed"])
            welfare = float(row["welfare"])
            game_scores = scores.setdefault(group, {})
            if seed in game_scores or not isfinite(welfare):
                raise ValueError("Duplicate game or invalid welfare in game_metrics.csv")
            game_scores[seed] = welfare

    if len(scores) != len(SENSORS) * len(ACTION_COUNTS) * len(LAMBDAS):
        raise ValueError("Unexpected group count in game_metrics.csv")
    for index, (sensors, actions) in enumerate(product(SENSORS, ACTION_COUNTS)):
        expected_seeds = set(range(index * 20, (index + 1) * 20))
        for value in LAMBDAS:
            if scores.get((sensors, actions, value), {}).keys() != expected_seeds:
                raise ValueError("Unexpected game seeds in game_metrics.csv")
    return {group: mean(game_scores.values()) for group, game_scores in scores.items()}


def plot_welfare(welfare_by_group):
    figure, panels = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True, facecolor="white")
    styles = (
        (3, "#0072B2", "o"),
        (4, "#D55E00", "s"),
        (5, "#009E73", "^"),
        (6, "#7B3294", "D"),
    )

    for panel, action_count in zip(panels, ACTION_COUNTS):
        for sensors, color, marker in styles:
            welfare = [100 * welfare_by_group[sensors, action_count, value] for value in LAMBDAS]
            panel.plot(
                LAMBDAS, welfare, color=color, marker=marker,
                linewidth=2, markersize=6, label=f"n = {sensors}",
            )

        panel.set_xticks(LAMBDAS, TICK_LABELS, rotation=90)
        panel.tick_params(axis="both", labelsize=12)
        panel.set_xlim(-0.045, 1.045)
        panel.set_xlabel("λ", fontsize=14)
        panel.set_title(f"{action_count} actions per sensor", fontsize=16, fontweight="semibold")
        panel.set_facecolor("white")
        panel.grid(axis="y", color="0.9")
        panel.set_axisbelow(True)

    panels[0].set_ylabel("Mean normalized welfare (%)", fontsize=14)
    handles, labels = panels[0].get_legend_handles_labels()
    figure.legend(
        handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.01),
        ncol=4, frameon=False, fontsize=13,
    )
    figure.subplots_adjust(left=0.085, right=0.985, bottom=0.27, top=0.92, wspace=0.08)
    return figure


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    welfare = load_welfare(project / "results" / "game_metrics.csv")
    figure = plot_welfare(welfare)
    output = project / "figures" / "welfare_vs_lambda"
    with plt.rc_context({"pdf.fonttype": 42}):
        figure.savefig(output.with_suffix(".pdf"))
    plt.close(figure)
