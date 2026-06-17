import random
from environment.demand_model import DemandModel

class MarketEnvironment:
    def __init__(self,commodity,max_steps):
        self.com=commodity
        self.max_steps=max_steps
        self.demand_model=DemandModel(commodity)
        self.reset()

    def reset(self):
        self.inventory=int(self.com["max_inventory"]*0.6)
        self.current_price=self.com["base_price"]
        self.competitor_price=round(self.com["base_price"]*(0.9+random.random()*0.2),2)
        self.day_of_week=random.randint(0,6)
        self.t=0
        self.done=False
        return self._observe()

    def _observe(self):
        demand=self.demand_model.compute(self.current_price,self.competitor_price,self.day_of_week)
        return{
            "inventory":self.inventory,
            "current_price":self.current_price,
            "competitor_price":self.competitor_price,
            "day_of_week":self.day_of_week,
            "demand":demand,
        }

    def _reward(self,units_sold,price,inventory):
        profit=(price-self.com["base_cost"])*units_sold
        stockout=-50.0 if inventory<=0 else 0.0
        overstock=-10.0 if inventory>self.com["max_inventory"]*0.9 else 0.0
        undercut_bonus=5.0 if price<self.competitor_price else 0.0
        return profit+stockout+overstock+undercut_bonus

    def step(self,price):
        self.current_price=price
        demand=self.demand_model.compute(price,self.competitor_price,self.day_of_week)
        units_sold=min(demand,self.inventory)
        revenue=round(price*units_sold,2)
        profit=round((price-self.com["base_cost"])*units_sold,2)
        self.inventory=self.inventory-units_sold+self.com["restock_rate"]
        self.inventory=min(self.inventory,self.com["max_inventory"])
        reward=self._reward(units_sold,price,self.inventory)
        self.day_of_week=(self.day_of_week+1)%7
        self.competitor_price=round(self.competitor_price*(0.97+random.random()*0.06),2)
        self.t+=1
        self.done=self.t>=self.max_steps
        next_state=self._observe()
        return next_state,reward,self.done,{"units":units_sold,"revenue":revenue,"profit":profit}