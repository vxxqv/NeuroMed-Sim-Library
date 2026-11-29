"""Render a fixed, fictional one-compartment marker example."""

import argparse
from pathlib import Path


def example_trace():
    """Return 17 ticks and the fraction remaining at each tick."""
    ticks = tuple(range(17))
    return ticks, tuple(0.5 ** (tick / 4) for tick in ticks)


def save_figure(output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ticks, fractions = example_trace()
    figure, axes = plt.subplots(figsize=(7.2, 4.4), dpi=120, layout="constrained")
    axes.plot(ticks, fractions, color="#286260", linewidth=2.5)
    axes.scatter(ticks[::4], fractions[::4], color="#286260", zorder=3)
    axes.set(
        title="Fictional marker decay",
        xlabel="Time (arbitrary ticks)",
        ylabel="Fraction remaining",
        xlim=(-0.4, ticks[-1] + 0.4),
        ylim=(0, 1.05),
        xticks=ticks[::4],
    )
    axes.grid(axis="y", color="#d2d7d9", linewidth=0.8)
    axes.spines[["top", "right"]].set_visible(False)
    try:
        figure.savefig(output, format="png", dpi=figure.dpi)
    finally:
        plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, metavar="PNG", help="Path for the PNG figure.")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("--output must name a .png file")
    save_figure(args.output)


if __name__ == "__main__":
    main()
