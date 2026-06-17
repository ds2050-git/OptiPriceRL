import math

class StateEncoder:
    def __init__(self,state_cfg,commodity):
        self.cfg=state_cfg
        self.com=commodity

    def _bucket(self,val,lo,hi,n):
        clamped=max(lo,min(hi,val))
        idx=math.floor(((clamped-lo)/(hi-lo))*n)
        return min(idx,n-1)

    def encode(self,state):
        inv_b=self._bucket(state["inventory"],0,self.com["max_inventory"],self.cfg["inventory_buckets"])
        dem_b=self._bucket(state["demand"],0,self.com["max_inventory"]*0.5,self.cfg["demand_buckets"])
        cp_b=self._bucket(state["competitor_price"],self.com["price_min"],self.com["price_max"],self.cfg["competitor_price_buckets"])
        dow_b=self._bucket(state["day_of_week"],0,6,self.cfg["day_of_week_buckets"])
        pr_b=self._bucket(state["current_price"],self.com["price_min"],self.com["price_max"],self.cfg["price_buckets"])
        return f"{inv_b}_{dem_b}_{cp_b}_{dow_b}_{pr_b}"

    def price_from_action(self,action):
        lo=self.com["price_min"]
        hi=self.com["price_max"]
        n=self.cfg["price_buckets"]
        step=(hi-lo)/(n-1)
        return round(lo+action*step,2)

    @property
    def num_actions(self):
        return self.cfg["price_buckets"]