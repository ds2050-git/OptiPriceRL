# OptiPriceRL

**Reinforcement learning based dynamic pricing engine for ecommerce commodities.**

A tabular Q-learning agent that learns optimal pricing strategies by interacting with a simulated market environment. The agent observes inventory levels, competitor prices, demand signals, and day-of-week seasonality — then learns to set prices that maximise long-term profit across four commodity types: electronics, grocery, fashion, and furniture.

---

## What It Does

The agent treats pricing as a sequential decision problem. At each timestep it observes the market state, picks a price from a discrete action space, and receives a reward based on profit earned, stockout penalties, overstock penalties, and competitor undercutting bonuses. Over 500 training episodes it shifts from random exploration to a stable greedy policy via epsilon decay.

The demand model uses price elasticity curves multiplied by seasonal factors and competitor effects, giving each commodity realistic and distinct demand behaviour. Furniture (low elasticity) learns to hold high prices. Grocery (high elasticity) learns to maximise volume at thin margins. Electronics and fashion fall in between.

---

## Project Structure

```
OptiPriceRL/
├── agent/
│   ├── q_learning_agent.py     Q-learning with epsilon-greedy and replay
│   └── replay_buffer.py        circular experience replay buffer
├── environment/
│   ├── market_env.py           RL environment: state, step, reward, reset
│   └── demand_model.py         price elasticity + seasonality + noise
├── engine/
│   └── pricing_engine.py       orchestrates agent + environment
├── utils/
│   ├── state_encoder.py        discretises continuous state into Q-table keys
│   └── metrics.py              tracks revenue, profit, units per episode
├── config.py                   hyperparameters and commodity definitions
├── train.py                    CLI training script
├── evaluate.py                 CLI evaluation script
├── plot.py                     generates full matplotlib report
└── val.py                      trains and evaluates all commodities at once
```

---

## Setup

```bash
pip install -r requirements.txt
```

---

## Usage

**train a single commodity**
```bash
python train.py --commodity electronics --episodes 500 --output qtable_electronics.json
```

**evaluate with a saved Q-table**
```bash
python evaluate.py --commodity electronics --qtable qtable_electronics.json
```

**train and evaluate all four commodities at once**
```bash
python val.py
```

**generate the full analytics report**
```bash
python plot.py
```
saves `pricing_report.png` with training curves, price distributions, train vs eval comparison, margin analysis, and epsilon decay.

---

## How It Works

**state space** — 5 dimensions, each discretised into buckets:
- inventory level (5 buckets)
- current demand estimate (5 buckets)
- competitor price (5 buckets)
- day of week (7 buckets)
- current price (10 buckets)

**action space** — 10 discrete price points linearly spaced between `price_min` and `price_max` per commodity.

**reward function**
```
reward = (price - base_cost) * units_sold
       + (-50  if inventory depleted)
       + (-10  if inventory > 90% capacity)
       + (+5   if price < competitor price)
```

**Q-table update** — Bellman equation applied to random minibatches sampled from the replay buffer:
```
Q(s,a) ← Q(s,a) + α * (r + γ * max Q(s',a') - Q(s,a))
```

---