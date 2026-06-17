from agent.q_learning_agent import QLearningAgent
from environment.market_env import MarketEnvironment
from utils.state_encoder import StateEncoder
from utils.metrics import Metrics

class PricingEngine:
    def __init__(self,agent_cfg,env_cfg,state_cfg,commodity):
        self.env=MarketEnvironment(commodity,env_cfg["max_steps_per_episode"])
        self.encoder=StateEncoder(state_cfg,commodity)
        self.agent=QLearningAgent(agent_cfg,self.encoder.num_actions)
        self.env_cfg=env_cfg
        self.metrics=Metrics()

    def _run_episode(self,ep,train=True):
        self.metrics.start_episode(ep)
        state=self.env.reset()
        while True:
            enc=self.encoder.encode(state)
            action=self.agent.select_action(enc) if train else self.agent._greedy(enc)
            price=self.encoder.price_from_action(action)
            next_state,reward,done,info=self.env.step(price)
            if train:
                next_enc=self.encoder.encode(next_state)
                self.agent.store(enc,action,reward,next_enc,done)
                self.agent.learn()
            self.metrics.record(price,info["units"],info["revenue"],info["profit"],reward)
            state=next_state
            if done:
                break
        if train:
            self.agent.decay_epsilon()
        self.metrics.end_episode()

    def train(self,progress_cb=None):
        n=self.env_cfg["total_episodes"]
        for ep in range(n):
            self._run_episode(ep,train=True)
            if progress_cb:
                progress_cb(ep,n,self.agent.exploration_rate,self.metrics)

    def evaluate(self,progress_cb=None):
        n=self.env_cfg["eval_episodes"]
        for ep in range(n):
            self._run_episode(ep,train=False)
            if progress_cb:
                progress_cb(ep,n,0.0,self.metrics)
        return self.metrics.summary(last=n)

    def get_q_table(self):
        return dict(self.Q) if hasattr(self,"Q") else dict(self.agent.Q)

    def load_q_table(self,table):
        self.agent.Q=table
        self.agent.epsilon=self.agent.epsilon_end