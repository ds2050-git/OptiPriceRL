import json,argparse
import config
from engine.pricing_engine import PricingEngine

def parse():
    p=argparse.ArgumentParser()
    p.add_argument("--commodity",default="electronics",choices=list(config.COMMODITIES.keys()))
    p.add_argument("--qtable",default="q_table.json")
    p.add_argument("--episodes",type=int,default=None)
    return p.parse_args()

def main():
    args=parse()
    com=config.COMMODITIES[args.commodity]
    env_cfg=dict(config.ENV)
    if args.episodes:
        env_cfg["eval_episodes"]=args.episodes

    engine=PricingEngine(config.AGENT,env_cfg,config.STATE,com)

    with open(args.qtable,"r") as f:
        raw=json.load(f)

    restored={}
    for k,v in raw.items():
        parts=k.rsplit(":",1)
        state=parts[0]
        action=int(parts[1])
        restored[(state,action)]=v
    engine.load_q_table(restored)

    print(f"Evaluating {com['name']} for {env_cfg['eval_episodes']} episodes...")
    results=engine.evaluate()

    print("\n===== Evaluation Results =====")
    print(f"Avg Profit  : {results['avg_profit']}")
    print(f"Avg Revenue : {results['avg_revenue']}")
    print(f"Avg Units   : {results['avg_units']}")

    last=engine.metrics.episodes[-1]
    print(f"\nSample episode price path: {last['price_history'][:10]}...")
    print(f"Sample episode rewards   : {last['reward_history'][:10]}...")

if __name__=="__main__":
    main()