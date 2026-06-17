import json,argparse,time
from tqdm import tqdm
import config
from engine.pricing_engine import PricingEngine

def parse():
    p=argparse.ArgumentParser()
    p.add_argument("--commodity",default="electronics",choices=list(config.COMMODITIES.keys()))
    p.add_argument("--output",default="q_table.json")
    p.add_argument("--episodes",type=int,default=None)
    return p.parse_args()

def main():
    args=parse()
    com=config.COMMODITIES[args.commodity]
    env_cfg=dict(config.ENV)
    if args.episodes:
        env_cfg["total_episodes"]=args.episodes

    engine=PricingEngine(config.AGENT,env_cfg,config.STATE,com)

    bar=tqdm(total=env_cfg["total_episodes"],desc=f"Training [{com['name']}]")

    def cb(ep,total,eps,metrics):
        bar.update(1)
        if (ep+1)%50==0:
            s=metrics.summary(last=50)
            bar.set_postfix(profit=f"{s['avg_profit']:.2f}",revenue=f"{s['avg_revenue']:.2f}",eps=f"{eps:.3f}")

    t0=time.time()
    engine.train(progress_cb=cb)
    bar.close()

    elapsed=round(time.time()-t0,2)
    print(f"\nTraining complete in {elapsed}s")

    s=engine.metrics.summary(last=50)
    print(f"Last 50 episodes — Avg Profit: {s['avg_profit']} | Avg Revenue: {s['avg_revenue']} | Avg Units: {s['avg_units']}")

    serialisable={f"{k[0]}:{k[1]}":v for k,v in engine.agent.Q.items()}
    with open(args.output,"w") as f:
        json.dump(serialisable,f)
    print(f"Q-table saved to {args.output}")

if __name__=="__main__":
    main()