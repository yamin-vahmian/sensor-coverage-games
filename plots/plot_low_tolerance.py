import csv
from pathlib import Path

from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator


LAMBDAS = tuple(step / 100 for step in range(11))


def load_rows(path):
    with path.open(newline="", encoding="utf-8") as source:
        rows = [
            row for row in csv.DictReader(source)
            if float(row["tolerance"]) in LAMBDAS
        ]
    rows.sort(key=lambda row: float(row["tolerance"]))
    if tuple(float(row["tolerance"]) for row in rows) != LAMBDAS:
        raise ValueError("Expected one CSV row for each lambda from 0 to 0.10")
    return rows


def plot_welfare(rows):
    lambdas = [float(row["tolerance"]) for row in rows]
    tick_labels = ["0 (BR)", *(f"{value:.2f}" for value in lambdas[1:])]
    panels = (
        ("(a) All 160 random games", "welfare_160", "#0072B2", "o", (96.2, 97.4), 0.2),
        ("(b) Games with an inefficient PNE (65)", "welfare_65", "#D55E00", "s", (91.0, 94.8), 0.5),
    )
    figure, axes = plt.subplots(1, 2, figsize=(12, 5), facecolor="white")
    for axis, (title, column, color, marker, limits, tick_step) in zip(axes, panels):
        welfare = [100 * float(row[column]) for row in rows]
        axis.plot(lambdas, welfare, color=color, marker=marker, linewidth=2, markersize=6, zorder=3)
        axis.axhline(welfare[0], color="0.45", linestyle="--", linewidth=1, label="BR reference")
        axis.legend(loc="lower center", frameon=False, fontsize=11)

        peak_index = max(range(len(welfare)), key=welfare.__getitem__)
        peak_lambda, peak_welfare = lambdas[peak_index], welfare[peak_index]
        axis.plot(
            peak_lambda, peak_welfare, marker=marker, markersize=10,
            markerfacecolor=color, markeredgecolor="black", markeredgewidth=1.3, zorder=4,
        )
        axis.annotate(
            f"λ = {peak_lambda:.2f}, {peak_welfare:.2f}%",
            xy=(peak_lambda, peak_welfare), xytext=(0.59, 0.95), textcoords="axes fraction",
            ha="center", va="top", fontsize=12,
            arrowprops={"arrowstyle": "-", "color": "0.35", "linewidth": 0.9, "shrinkB": 6},
        )

        axis.set_title(title, fontsize=15, fontweight="semibold")
        axis.set_xlabel("λ", fontsize=14)
        axis.set_ylabel("Mean normalized welfare (%)", fontsize=14)
        axis.set_ylim(limits)
        axis.set_xlim(-0.005, 0.105)
        axis.set_xticks(lambdas, tick_labels, rotation=90)
        axis.tick_params(axis="both", labelsize=12)
        axis.yaxis.set_major_locator(MultipleLocator(tick_step))
        axis.set_facecolor("white")
        axis.grid(axis="y", color="0.9")
        axis.set_axisbelow(True)

    figure.tight_layout()
    return figure


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    figure = plot_welfare(load_rows(project / "results" / "sweep_summary.csv"))
    output = project / "figures" / "low_tolerance"
    with plt.rc_context({"pdf.fonttype": 42}):
        figure.savefig(output.with_suffix(".pdf"))
    plt.close(figure)
