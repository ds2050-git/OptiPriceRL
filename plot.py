import json,os,sys,argparse
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.ticker import FuncFormatter
import config
from engine.pricing_engine import PricingEngine

COLORS={
    "electronics":"#378ADD",
    "grocery":"#1D9E75",
    "fashion":"#D4537E",
    "furniture":"#BA7517",
}

STYLE={
    "axes.facecolor":"#F8F8F8",
    "figure.facecolor":"#FFFFFF",
    "axes.spines.top":False,
    "axes.spines.right":False,
    "axes.grid":True,
    "grid.color":"#E0E0E0",
    "grid.linewidth":0.6,
    "font.family":"monospace",
}

def money(x,pos):
    if x>=1000:
        return f"${x/1000:.0f}k"
    return f"${x:.0f}"

def run_engine(commodity_key,qtable_path,episodes=50):
    com=config.COMMODITIES[commodity_key]
    env_cfg=dict(config.ENV)
    env_cfg["eval_episodes"]=episodes
    engine=PricingEngine(config.AGENT,env_cfg,config.STATE,com)
    with open(qtable_path,"r") as f:
        raw=json.load(f)
    restored={}
    for k,v in raw.items():
        parts=k.rsplit(":",1)
        restored[(parts[0],int(parts[1]))]=v
    engine.load_q_table(restored)
    engine.evaluate()
    return engine.metrics.episodes

def train_curve(commodity_key,episodes=500):
    com=config.COMMODITIES[commodity_key]
    env_cfg=dict(config.ENV)
    env_cfg["total_episodes"]=episodes
    engine=PricingEngine(config.AGENT,env_cfg,config.STATE,com)
    engine.train()
    return engine.metrics.episodes

def smooth(arr,w=20):
    if len(arr)<w:
        return arr
    kernel=np.ones(w)/w
    return np.convolve(arr,kernel,mode="valid").tolist()

def plot_all(commodities,qtable_dir,out="pricing_report.png"):
    plt.rcParams.update(STYLE)

    fig=plt.figure(figsize=(20,24))
    fig.suptitle("RL Dynamic Pricing Engine — Full Report",fontsize=16,fontweight="bold",y=0.98,color="#1a1a1a")

    gs=gridspec.GridSpec(5,4,figure=fig,hspace=0.55,wspace=0.38)

    train_data={}
    eval_data={}

    print("\nRunning training curves (fresh)...")
    for com in commodities:
        print(f"  Training {com}...")
        train_data[com]=train_curve(com,episodes=500)

    print("\nLoading eval data from Q-tables...")
    for com in commodities:
        path=os.path.join(qtable_dir,f"qtable_{com}.json")
        if not os.path.exists(path):
            print(f"  WARNING: {path} not found, skipping eval for {com}")
            eval_data[com]=[]
        else:
            print(f"  Evaluating {com}...")
            eval_data[com]=run_engine(com,path,episodes=50)

    # ── ROW 0: training profit curves ──────────────────────────────────────
    for i,com in enumerate(commodities):
        ax=fig.add_subplot(gs[0,i])
        profits=[e["total_profit"] for e in train_data[com]]
        raw_x=list(range(len(profits)))
        sm=smooth(profits,20)
        sm_x=list(range(len(sm)))
        ax.plot(raw_x,profits,color=COLORS[com],alpha=0.18,linewidth=0.8)
        ax.plot(sm_x,sm,color=COLORS[com],linewidth=2.2)
        ax.set_title(f"{com.capitalize()}\nTraining Profit",fontsize=9,fontweight="bold")
        ax.set_xlabel("Episode",fontsize=7)
        ax.yaxis.set_major_formatter(FuncFormatter(money))
        ax.tick_params(labelsize=7)

    # ── ROW 1: price distributions ─────────────────────────────────────────
    for i,com in enumerate(commodities):
        ax=fig.add_subplot(gs[1,i])
        all_prices=[]
        for e in eval_data[com]:
            all_prices.extend(e["price_history"])
        if not all_prices:
            continue
        com_cfg=config.COMMODITIES[com]
        bins=np.linspace(com_cfg["price_min"],com_cfg["price_max"],20)
        ax.hist(all_prices,bins=bins,color=COLORS[com],alpha=0.85,edgecolor="white",linewidth=0.4)
        ax.axvline(np.mean(all_prices),color="#333333",linewidth=1.5,linestyle="--",label=f"mean ${np.mean(all_prices):.0f}")
        ax.axvline(com_cfg["base_price"],color="#999999",linewidth=1.0,linestyle=":",label=f"base ${com_cfg['base_price']}")
        ax.set_title(f"{com.capitalize()}\nPrice Distribution",fontsize=9,fontweight="bold")
        ax.set_xlabel("Price ($)",fontsize=7)
        ax.set_ylabel("Frequency",fontsize=7)
        ax.legend(fontsize=6,frameon=False)
        ax.tick_params(labelsize=7)

    # ── ROW 2: reward trajectory per episode ───────────────────────────────
    for i,com in enumerate(commodities):
        ax=fig.add_subplot(gs[2,i])
        for j,ep in enumerate(eval_data[com][:10]):
            ax.plot(ep["reward_history"],color=COLORS[com],alpha=0.35,linewidth=0.9)
        if eval_data[com]:
            mean_r=[np.mean([ep["reward_history"][s] for ep in eval_data[com] if s<len(ep["reward_history"])]) for s in range(config.ENV["max_steps_per_episode"])]
            ax.plot(mean_r,color=COLORS[com],linewidth=2.5,label="mean")
        ax.set_title(f"{com.capitalize()}\nReward per Step",fontsize=9,fontweight="bold")
        ax.set_xlabel("Step",fontsize=7)
        ax.set_ylabel("Reward",fontsize=7)
        ax.legend(fontsize=6,frameon=False)
        ax.tick_params(labelsize=7)

    # ── ROW 3: train vs eval bar chart ─────────────────────────────────────
    ax_bar=fig.add_subplot(gs[3,:2])
    x=np.arange(len(commodities))
    w=0.35
    train_profits=[np.mean([e["total_profit"] for e in train_data[c][-50:]]) for c in commodities]
    eval_profits=[np.mean([e["total_profit"] for e in eval_data[c]]) if eval_data[c] else 0 for c in commodities]
    b1=ax_bar.bar(x-w/2,train_profits,w,label="Train (last 50)",color=[COLORS[c] for c in commodities],alpha=0.55,edgecolor="white")
    b2=ax_bar.bar(x+w/2,eval_profits,w,label="Eval",color=[COLORS[c] for c in commodities],alpha=0.95,edgecolor="white")
    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels([c.capitalize() for c in commodities],fontsize=9)
    ax_bar.set_title("Train vs Eval — Avg Profit per Episode",fontsize=10,fontweight="bold")
    ax_bar.yaxis.set_major_formatter(FuncFormatter(money))
    ax_bar.legend(fontsize=8,frameon=False)
    ax_bar.tick_params(labelsize=8)
    for bar in list(b1)+list(b2):
        h=bar.get_height()
        ax_bar.text(bar.get_x()+bar.get_width()/2,h+500,f"${h/1000:.1f}k",ha="center",va="bottom",fontsize=6.5)

    # ── ROW 3: units sold comparison ───────────────────────────────────────
    ax_units=fig.add_subplot(gs[3,2:])
    eval_units=[np.mean([e["total_units"] for e in eval_data[c]]) if eval_data[c] else 0 for c in commodities]
    bars=ax_units.bar([c.capitalize() for c in commodities],eval_units,color=[COLORS[c] for c in commodities],alpha=0.88,edgecolor="white",width=0.5)
    ax_units.set_title("Avg Units Sold per Episode (Eval)",fontsize=10,fontweight="bold")
    ax_units.set_ylabel("Units",fontsize=8)
    ax_units.tick_params(labelsize=8)
    for bar,val in zip(bars,eval_units):
        ax_units.text(bar.get_x()+bar.get_width()/2,bar.get_height()+5,f"{val:.0f}",ha="center",va="bottom",fontsize=8)

    # ── ROW 4: epsilon decay + margin analysis ─────────────────────────────
    ax_eps=fig.add_subplot(gs[4,:2])
    eps=config.AGENT["epsilon_start"]
    decay=config.AGENT["epsilon_decay"]
    end=config.AGENT["epsilon_end"]
    eps_curve=[max(end,config.AGENT["epsilon_start"]*decay**i) for i in range(500)]
    ax_eps.plot(eps_curve,color="#534AB7",linewidth=2.2)
    ax_eps.fill_between(range(500),eps_curve,alpha=0.12,color="#534AB7")
    ax_eps.set_title("Exploration Rate Decay (ε)",fontsize=10,fontweight="bold")
    ax_eps.set_xlabel("Episode",fontsize=8)
    ax_eps.set_ylabel("Epsilon",fontsize=8)
    ax_eps.tick_params(labelsize=8)

    ax_margin=fig.add_subplot(gs[4,2:])
    margins=[]
    for c in commodities:
        com_cfg=config.COMMODITIES[c]
        avg_price=np.mean([p for e in eval_data[c] for p in e["price_history"]]) if eval_data[c] else com_cfg["base_price"]
        margin=((avg_price-com_cfg["base_cost"])/avg_price)*100
        margins.append(round(margin,1))
    bars=ax_margin.bar([c.capitalize() for c in commodities],margins,color=[COLORS[c] for c in commodities],alpha=0.88,edgecolor="white",width=0.5)
    ax_margin.set_title("Avg Gross Margin % (Eval Prices)",fontsize=10,fontweight="bold")
    ax_margin.set_ylabel("Margin %",fontsize=8)
    ax_margin.tick_params(labelsize=8)
    for bar,val in zip(bars,margins):
        ax_margin.text(bar.get_x()+bar.get_width()/2,bar.get_height()+0.5,f"{val}%",ha="center",va="bottom",fontsize=8)

    plt.savefig(out,dpi=150,bbox_inches="tight",facecolor="white")
    print(f"\nPlot saved to {out}")

def parse():
    p=argparse.ArgumentParser()
    p.add_argument("--qtable_dir",default=".",help="Directory containing qtable_*.json files")
    p.add_argument("--output",default="pricing_report.png")
    p.add_argument("--commodities",nargs="+",default=["electronics","grocery","fashion","furniture"])
    return p.parse_args()

if __name__=="__main__":
    args=parse()
    plot_all(args.commodities,args.qtable_dir,args.output)