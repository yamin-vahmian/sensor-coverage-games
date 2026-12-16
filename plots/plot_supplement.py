import csv
from pathlib import Path

from matplotlib import pyplot as plt


def plot_summary(rows):
    lambdas = [float(row["tolerance"]) for row in rows]
    tick_labels = ["0 (BR)", *(row["tolerance"] for row in rows[1:])]
    panels = (
        (
            "(a) Mean normalized welfare", "Mean normalized welfare (%)", (70, 102),
            (
                ("welfare_160", "All games (160)", "#0072B2", "o"),
                ("welfare_65", "At least one inefficient PNE (65)", "#D55E00", "s"),
                ("welfare_95", "All PNE are optimal (95)", "#009E73", "^"),
            ),
        ),
        (
            "(b) Worst-PNE visits and occupancy", "Percentage (%)", (0, 105),
            (
                ("reach_65", "Probability of reaching a worst PNE", "#7B3294", "D"),
                ("occupancy_65", "Time spent at a worst PNE", "#595959", "v"),
            ),
        ),
    )

    with plt.rc_context({"font.size": 11}):
        figure, axes = plt.subplots(1, 2, figsize=(9, 4.7), facecolor="white")
        for axis, (title, ylabel, limits, curves) in zip(axes, panels):
            for column, label, color, marker in curves:
                values = [100 * float(row[column]) for row in rows]
                axis.plot(lambdas, values, label=label, color=color, marker=marker, markersize=5)

            axis.set(title=title, xlabel="λ", ylabel=ylabel, ylim=limits, facecolor="white")
            axis.set_xticks(lambdas, tick_labels, rotation=90)
            axis.grid(axis="y", color="0.9")
            axis.set_axisbelow(True)
            axis.legend(loc="upper center", bbox_to_anchor=(0.5, -0.33), frameon=False)

    figure.subplots_adjust(left=0.085, right=0.98, bottom=0.39, top=0.92, wspace=0.25)
    return figure


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    with (project / "results" / "summary.csv").open(encoding="utf-8", newline="") as source:
        figure = plot_summary(list(csv.DictReader(source)))

    output = project / "figures" / "equilibrium_visits"
    with plt.rc_context({"pdf.fonttype": 42}):
        figure.savefig(output.with_suffix(".pdf"))
    plt.close(figure)
