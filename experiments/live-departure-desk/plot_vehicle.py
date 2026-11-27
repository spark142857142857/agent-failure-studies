"""Plot the first eight matched station calls against the two observed vehicle-status timestamps."""
import argparse
import json
from pathlib import Path
from vehicle_comparison import OUTPUT


def render(ledger, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    rows = [r for r in ledger["measurements"] if r["earlier_board"]][:8]
    if not rows:
        raise ValueError("The stream has no matched station calls")
    fig, ax = plt.subplots(figsize=(9.5, 2.35 + 0.49 * len(rows)), layout="constrained")
    forecast_color, timetable_color, interval_color = "#006b79", "#b24f14", "#242a30"
    for y, r in enumerate(rows):
        lo, hi, record = r["standing_stamp"], r["downstream_stamp"], r["earlier_board"]
        ax.plot([0, (hi - lo) / 60], [y,y], color=interval_color, linewidth=3.5, solid_capstyle="butt", zorder=3)
        ax.plot((record["scheduled"] - lo) / 60, y + 0.11, marker="s", markerfacecolor="white", markeredgecolor=timetable_color,
                markersize=7, markeredgewidth=1.5, zorder=4)
        ax.plot((record["forecast"] - lo) / 60, y - 0.11, marker="o", color=forecast_color, markersize=7, zorder=5)
    ax.set_yticks(range(len(rows)), [f"{r['station']} · {r['train']}" for r in rows])
    ax.set_ylim(len(rows) - 0.4, -0.65)
    ax.axvline(0, color="#777777", linestyle=":", linewidth=1)
    ax.grid(axis="x", color="#e7e8e8")
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, pad=7)
    ax.set_xlabel("Minutes relative to the last report of standing at the station", labelpad=12)
    ax.set_title("When did the station expect the train to leave?", loc="left", fontweight="bold", fontsize=16, pad=37)
    handles = [Line2D([],[],marker="o",linestyle="",color=forecast_color,label="Earlier board forecast"),
               Line2D([],[],marker="s",linestyle="",markerfacecolor="white",markeredgecolor=timetable_color,label="Printed timetable"),
               Line2D([],[],linewidth=3.5,color=interval_color,label="Observed change of station status")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0,1.005), borderaxespad=0, frameon=False,
              ncols=3, handlelength=1.5, columnspacing=1.4, fontsize=9)
    fig.savefig(output,dpi=145,facecolor="white",metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger",type=Path,default=OUTPUT)
    p.add_argument("--output",type=Path,default=Path(__file__).with_name("station-call-comparison.png"))
    args=p.parse_args()
    render(json.loads(args.ledger.read_bytes()),args.output)
