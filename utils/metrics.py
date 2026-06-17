class Metrics:
    def __init__(self):
        self.episodes=[]
        self._cur=None

    def start_episode(self,ep):
        self._cur={
            "episode":ep,
            "total_revenue":0.0,
            "total_profit":0.0,
            "total_units":0,
            "price_history":[],
            "reward_history":[],
            "steps":0,
        }

    def record(self,price,units,revenue,profit,reward):
        self._cur["total_revenue"]+=revenue
        self._cur["total_profit"]+=profit
        self._cur["total_units"]+=units
        self._cur["price_history"].append(round(price,2))
        self._cur["reward_history"].append(round(reward,4))
        self._cur["steps"]+=1

    def end_episode(self):
        c=self._cur
        c["avg_price"]=round(sum(c["price_history"])/c["steps"],2)
        c["avg_reward"]=round(sum(c["reward_history"])/c["steps"],4)
        self.episodes.append(dict(c))
        self._cur=None

    def summary(self,last=50):
        sl=self.episodes[-last:]
        n=len(sl)
        return{
            "avg_profit":round(sum(e["total_profit"] for e in sl)/n,2),
            "avg_revenue":round(sum(e["total_revenue"] for e in sl)/n,2),
            "avg_units":round(sum(e["total_units"] for e in sl)/n,2),
        }