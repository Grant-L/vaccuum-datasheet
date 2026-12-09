"""Layer 2: conversion and figure.

Reads data/measurements.csv (layer 1) and laws/response_laws.py (layer 3),
writes out/yield_floors.csv and out/operating_point_map.png.

Run from the repository root:  python3 scripts/build_map.py
"""

import csv
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from laws.response_laws import LAWS  # noqa: E402

# CODATA values, SI.
ALPHA = 7.2973525693e-3
M_E = 9.1093837015e-31
C = 299792458.0
E_CHARGE = 1.602176634e-19
HBAR = 1.054571817e-34
H = 2 * math.pi * HBAR

# Schwinger field and electron Compton frequency.
E_S = M_E**2 * C**3 / (E_CHARGE * HBAR)
F_COMPTON = M_E * C**2 / H

# One-loop (Euler-Heisenberg) birefringence written in the common form
# delta_n = (1/2)(E/E_y)^2. The one-loop coefficient for a probe against a
# linearly polarized field is delta_n = (2*alpha/(15*pi)) * (E/E_S)^2,
# so E_y(one loop) = E_S * sqrt(15*pi/(4*alpha)).
E_Y_ONE_LOOP = E_S * math.sqrt(15 * math.pi / (4 * ALPHA))


def read_measurements():
    with open(ROOT / "data" / "measurements.csv", newline="") as fh:
        return list(csv.DictReader(fh))


def yield_floor(row, law):
    """Lowest equivalent yield field this row still allows under this law.

    Returns (value_or_None, basis). A polarization signal scales as
    delta_n^2, and delta_n scales as 1/E_y^2, so a limit R on the signal
    ratio to one loop gives  E_y >= E_y(one loop) / R**(1/4).
    """
    kind = row["bias_kind"]
    if kind not in law.sectors:
        return None, "law does not respond to this kind of bias"
    limit = row["signal_ratio_limit"].strip()
    if limit and not law.birefringent:
        return None, "law gives no birefringence; a polarization result cannot bound it"
    if limit:
        return E_Y_ONE_LOOP / float(limit) ** 0.25, "signal-ratio limit"
    if row["id"] == "magnetar_ixpe":
        return float(row["field_v_per_m"]), "existence: the vacuum carries this bias without rupture"
    return None, "no conversion written yet"


def write_floors(rows):
    out = ROOT / "out" / "yield_floors.csv"
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["measurement", "law", "yield_floor_v_per_m", "in_schwinger_fields", "basis"])
        for row in rows:
            for law in LAWS:
                value, basis = yield_floor(row, law)
                w.writerow([
                    row["id"], law.key,
                    f"{value:.3g}" if value else "",
                    f"{value / E_S:.3g}" if value else "",
                    basis,
                ])
    return out


INK = "#191919"
INK_2 = "#666666"
COLORS = {  # fixed categorical order, validated on a white surface
    "static_E": "#257de0",
    "static_B": "#f47230",
    "radiation": "#00b894",
    "boost_defined": "#f2a600",
}
LABELS = {
    "static_E": "Static electric bias",
    "static_B": "Static magnetic bias",
    "radiation": "Radiation pump",
    "boost_defined": "Critical only in a boosted frame",
}
SHORT = {
    "xfel_2026": "XFEL pump-probe, 2026",
    "pvlas_2020": "PVLAS magnet",
    "muonic_h_2013": "Muonic hydrogen",
    "u91_lamb_2005": "Hydrogen-like uranium",
    "magnetar_ixpe": "Magnetar surface",
    "slac_e144": "SLAC E-144 (lab-frame field)",
}


def draw(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, (dc, ac) = plt.subplots(
        1, 2, sharey=True, figsize=(11, 6.2),
        gridspec_kw={"width_ratios": [1.15, 3], "wspace": 0.04},
    )
    for ax in (dc, ac):
        ax.set_yscale("log")
        ax.set_ylim(1e-11, 1e3)
        ax.grid(True, which="major", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#bbbbbb")
        ax.tick_params(colors=INK_2, length=3)
        ax.axhline(1.0, color=INK_2, linewidth=1, linestyle=(0, (4, 3)))

    plotted = [r for r in rows if r["field_v_per_m"].strip()]
    static = [r for r in plotted if float(r["frequency_hz"]) == 0]
    driven = [r for r in plotted if float(r["frequency_hz"]) > 0]

    # DC panel: one slot per measurement, ordered by field.
    static.sort(key=lambda r: float(r["field_v_per_m"]))
    for i, r in enumerate(static):
        y = float(r["field_v_per_m"]) / E_S
        dc.scatter([i], [y], s=90, color=COLORS[r["bias_kind"]],
                   edgecolor="white", linewidth=2, zorder=3)
        last = i == len(static) - 1
        below = r["id"] == "u91_lamb_2005"
        if below:
            offset, align = (-10, -16), "right"
        elif last:
            offset, align = (10, 10), "right"
        else:
            offset, align = (0, 10), "center"
        if r["id"] == "muonic_h_2013":
            offset, align = (9, -4), "left"
        dc.annotate(SHORT[r["id"]], (i, y), xytext=offset,
                    textcoords="offset points", ha=align, color=INK, fontsize=9)
    dc.set_xlim(-0.7, len(static) - 0.3)
    dc.set_xticks([])
    dc.set_xlabel("Zero frequency (static bias)", color=INK_2)
    dc.set_ylabel("Field reached, in units of the Schwinger field", color=INK_2)
    dc.annotate("Schwinger field", (-0.65, 1.0), xytext=(0, 4),
                textcoords="offset points", color=INK_2, fontsize=8.5)

    # Driven panel: log frequency.
    ac.set_xscale("log")
    ac.set_xlim(1e9, 1e26)
    ac.spines["left"].set_visible(False)
    ac.tick_params(axis="y", length=0)
    for r in driven:
        x = float(r["frequency_hz"])
        y = float(r["field_v_per_m"]) / E_S
        hollow = r["bias_kind"] == "boost_defined"
        ac.scatter([x], [y], s=90,
                   facecolor="white" if hollow else COLORS[r["bias_kind"]],
                   edgecolor=COLORS[r["bias_kind"]] if hollow else "white",
                   linewidth=2, zorder=3)
        ac.annotate(SHORT[r["id"]], (x, y), xytext=(10, -3 if hollow else 8),
                    textcoords="offset points", ha="left", color=INK, fontsize=9)
    ac.axvline(F_COMPTON, color=INK_2, linewidth=1, linestyle=(0, (1, 3)))
    ac.annotate("Electron Compton\nfrequency", (F_COMPTON, 1e-10), xytext=(-6, 0),
                textcoords="offset points", ha="right", color=INK_2, fontsize=8.5)
    ac.annotate("Collider light-by-light:\nno single field value",
                (1.45e24, 2e2), ha="center", va="top", color=INK_2, fontsize=8.5)
    ac.annotate("Cavity invariance tests sit near here\nat zero bias (not plotted)",
                (3e14, 3e-11), ha="center", va="bottom", color=INK_2, fontsize=8.5)
    ac.set_xlabel("Frequency of the bias or pump (Hz)", color=INK_2)

    handles = [
        plt.Line2D([], [], marker="o", linestyle="", markersize=9,
                   markerfacecolor="white" if k == "boost_defined" else COLORS[k],
                   markeredgecolor=COLORS[k] if k == "boost_defined" else "white",
                   markeredgewidth=2, label=LABELS[k])
        for k in ("static_E", "static_B", "radiation", "boost_defined")
    ]
    ac.legend(handles=handles, loc="lower right", frameon=False, labelcolor=INK,
              fontsize=9, bbox_to_anchor=(1.0, 0.2))

    fig.suptitle("Where the vacuum has been biased, and how fast",
                 x=0.07, ha="left", color=INK, fontsize=14, fontweight="bold")
    fig.text(0.07, 0.915,
             "First pass. Each point is a measurement with a lab-frame field value; "
             "empty regions are untested operating points.",
             color=INK_2, fontsize=9.5)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.87, bottom=0.1)
    out = ROOT / "out" / "operating_point_map.png"
    fig.savefig(out, dpi=200, facecolor="white")
    return out


if __name__ == "__main__":
    measurements = read_measurements()
    print("Schwinger field         %.4g V/m" % E_S)
    print("One-loop yield field    %.4g V/m (%.1f Schwinger fields)" % (E_Y_ONE_LOOP, E_Y_ONE_LOOP / E_S))
    print("wrote", write_floors(measurements))
    print("wrote", draw(measurements))
