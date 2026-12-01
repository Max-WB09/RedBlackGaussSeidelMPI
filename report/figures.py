#!/usr/bin/env python3
"""Generate the report charts from the summary.csv files produced by analyze.py.

Usage: python3 report/figures.py
Reads results/slurm/n512, results/slurm/n2048 and results/ftz/n2048.
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report"
SERIES = [
    ("n512", ROOT / "results/slurm/n512", "N = 512"),
    ("n2048", ROOT / "results/slurm/n2048", "N = 2048"),
    ("n2048ftz", ROOT / "results/ftz/n2048", "N = 2048 com FTZ/DAZ"),
]
BLUE, ORANGE, AQUA, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984"
INK, MUTED = "#0b0b0b", "#52514e"

plt.rcParams.update({
    "font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False,
})


def load(directory):
    with (directory / "summary.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [{k: float(v) for k, v in row.items()} for row in rows]


def speedup(ax, rows, title):
    p = [r["processes"] for r in rows]
    ax.plot(p, [r["amdahl_speedup"] for r in rows], color=ORANGE, lw=3.2,
            marker="o", ms=5, label="Teto de Amdahl", zorder=2)
    ax.plot(p, p, color=INK, lw=1, ls=(0, (3, 2)), label="Ideal (S = P)",
            zorder=3)
    ax.plot(p, [r["speedup"] for r in rows], color=BLUE, lw=2, marker="o",
            ms=4, label="Medido")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log", base=2)
    ax.set_xticks(p, [str(int(x)) for x in p])
    ax.set_yticks([0.5, 1, 2, 4, 8, 16, 32, 64],
                  ["0,5", "1", "2", "4", "8", "16", "32", "64"])
    ax.set(xlabel="Processos MPI (P)", ylabel="Speed-up", title=title)
    ax.grid(alpha=0.2, lw=0.5)
    ax.axvspan(48, 72, color=GRAY, alpha=0.08, lw=0)
    ax.text(64, 0.55, "HT", ha="center", color=MUTED, fontsize=7)


def phases(ax, rows, title):
    labels = [str(int(r["processes"])) for r in rows]
    parts = [("compute_seconds", "Computação local", BLUE, None),
             ("verify_min_seconds", "Verificação: custo (mín.)", ORANGE, None),
             ("verify_wait_seconds", "Verificação: espera", "#f6b89c", "////"),
             ("exchange_seconds", "Troca de bordas", AQUA, None)]
    bottom = [0.0] * len(rows)
    for key, label, color, hatch in parts:
        values = [r[key] for r in rows]
        ax.bar(labels, values, bottom=bottom, color=color, label=label,
               edgecolor="white", linewidth=1, hatch=hatch, width=0.7)
        bottom = [a + b for a, b in zip(bottom, values)]
    ax.set(xlabel="Processos MPI (P)", ylabel="Tempo médio por processo (s)",
           title=title)
    ax.grid(axis="y", alpha=0.2, lw=0.5)


def main():
    data = {key: load(path) for key, path, _ in SERIES}
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.5), sharey=True)
    for ax, (key, _, title) in zip(axes, SERIES):
        speedup(ax, data[key], title)
    for ax in axes[1:]:
        ax.set_ylabel("")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, fontsize=7.5)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(OUT / "fig_speedup.png", dpi=220)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.6))
    for ax, (key, _, title) in zip(axes, SERIES):
        phases(ax, data[key], title)
    for ax in axes[1:]:
        ax.set_ylabel("")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, fontsize=7.5)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(OUT / "fig_phases.png", dpi=220)
    plt.close(fig)
    print("wrote report/fig_speedup.png and report/fig_phases.png")


if __name__ == "__main__":
    main()
