"""Render the held-out three-way merge comparison using the actual read-back results."""
import json
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

STUDY = Path(__file__).resolve().parent
data = json.loads((STUDY/"transfer-results.json").read_text())["results"]
states = [("current", "Original document"), ("far", "A distant line changed"),
          ("adjacent", "The adjacent line changed"), ("target_changed", "The intended line changed"),
          ("old_value_elsewhere", "Old value now on another line")]
policies = [("exact_quote", "Unique text match"), ("git_merge_file", "Git three-way merge")]
appearance = {"correct_save": ("#d8ebe5", "#17483e", "Saved correctly"),
              "correct_conflict": ("#dce8f2", "#163f60", "Conflict preserved file"),
              "conservative_refusal": ("#f7e9c5", "#614618", "Valid edit declined"),
              "incorrect_write": ("#f6d8d1", "#762f27", "Wrong line edited")}
fig, ax = plt.subplots(figsize=(10.6, 4.7))
fig.patch.set_facecolor("white")
ax.set(xlim=(0, 10.6), ylim=(0, 4.7))
ax.axis("off")
ax.text(.1, 4.45, "Saving a proposal after the document changes", va="center", fontsize=19,
        fontweight="bold", color="#172e3b")
ax.text(.1, 4.03, "Six saved proposals from three new guides, each tested on the same five file states.",
        fontsize=10.5, color="#435967")
for j, (_, label) in enumerate(policies):
    ax.text(4.65+3.48*j,3.52,label,ha="center",fontsize=11.5,fontweight="bold",color="#223946")
for i, (state, label) in enumerate(states):
    y = 3.03 - i*.61
    ax.text(.1,y,label,va="center",fontsize=11,color="#253746")
    for j,(policy, _) in enumerate(policies):
        grouped = Counter(row["results"][policy][state]["outcome"] for row in data.values())
        assert len(grouped) == 1 and sum(grouped.values()) == 6
        outcome, n = grouped.most_common(1)[0]
        bg, ink, label = appearance[outcome]
        x = 3.02 + j*3.48
        ax.add_patch(FancyBboxPatch((x,y-.22),3.28,.43,boxstyle="round,pad=0.03,rounding_size=0.08",
                                     facecolor=bg,edgecolor="none"))
        ax.text(x+1.64,y,f"{label} · {n}/6",ha="center",va="center",fontsize=10.4,color=ink)
fig.subplots_adjust(left=.035,right=.985,bottom=.03,top=.99)
fig.savefig(STUDY/"merge-outcomes.png",dpi=160,facecolor="white")
