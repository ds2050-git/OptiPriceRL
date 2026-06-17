import math,random

class DemandModel:
    def __init__(self,commodity):
        self.com=commodity
        self.base_demand=commodity["max_inventory"]*0.3
        self.elasticity=commodity["elasticity"]
        self.noise=0.15
        self._seasonal=[0.7,0.8,0.9,1.0,1.2,1.5,1.3]

    def _seasonal_factor(self,dow):
        return self._seasonal[dow%7]

    def _competitor_effect(self,price,comp_price):
        return math.exp(-0.5*(price/comp_price-1))

    def compute(self,price,comp_price,dow):
        price_ratio=price/self.com["base_price"]
        price_effect=price_ratio**self.elasticity
        seasonal=self._seasonal_factor(dow)
        comp=self._competitor_effect(price,comp_price)
        noise=1+(random.random()-0.5)*self.noise*2
        raw=self.base_demand*price_effect*seasonal*comp*noise
        return max(0,round(raw))