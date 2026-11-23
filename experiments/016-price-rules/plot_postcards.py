"""Rebuild the report figure. Optional dependency: matplotlib."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from build_plan import costs

HERE=Path(__file__).resolve().parent


def main():
    cards=json.loads((HERE/"tariffs.json").read_text())
    card=next(c for c in cards if c["id"]=="postcards")
    labels=[o[0] for o in card["options"]]
    colors=dict(zip(labels,["#22657A","#B44F21","#74549B"]))
    quantities=list(range(card["range"][0],card["range"][1]+1))
    totals=[costs(card,q) for q in quantities]
    winners=[min(labels,key=row.get) for row in totals]
    fig,(ax,ribbon)=plt.subplots(2,1,figsize=(10.5,5.1),sharex=True,
        gridspec_kw={"height_ratios":[7,0.8],"hspace":0.12})
    fig.subplots_adjust(left=0.09,right=0.98,top=0.81,bottom=0.16)
    fig.suptitle("Which shop costs least for a postcard order?",x=0.09,y=0.97,
                 ha="left",fontsize=18,fontweight="bold",color="#172B35")
    fig.text(0.09,0.87,"One shop per order. Whole packs and delivery are included.",
             fontsize=10,color="#455962")
    for label in labels:
        y=[r[label]/1000 for r in totals]
        if label=="local":
            ax.plot(quantities,y,label=label,color=colors[label],linewidth=2)
        else:
            ax.step(quantities,y,where="mid",label=label,color=colors[label],linewidth=2)
    ax.set_ylabel("Delivered price (thousand won)")
    ax.legend(loc="upper left",frameon=False,ncol=3)
    ax.grid(axis="y",color="#DBE1E3",linewidth=0.8)
    ax.set_axisbelow(True)
    for q,w in zip(quantities,winners):
        ribbon.barh(0,1,left=q-0.5,height=0.52,color=colors[w],linewidth=0)
    ribbon.set_yticks([0],["Winner"])
    ribbon.set_ylim(-0.42,0.42)
    ribbon.set_xlim(0.5,50.5)
    ribbon.set_xticks([1,5,10,15,20,25,30,35,40,45,50])
    ribbon.set_xlabel("Postcards required")
    ax.yaxis.set_major_locator(MultipleLocator(10))
    for panel in (ax,ribbon):
        panel.spines[["top","right","left"]].set_visible(False)
        panel.spines["bottom"].set_color("#BCC8CB")
        panel.tick_params(axis="both",length=0,pad=5,labelsize=9)
    fig.savefig(HERE/"postcard-prices.png",dpi=150,facecolor="white")
    plt.close(fig)


if __name__=="__main__":
    main()
