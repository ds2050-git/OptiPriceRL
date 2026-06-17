from agent.replay_buffer import ReplayBuffer

class QLearningAgent:
    def __init__(self,agent_cfg,num_actions):
        self.alpha=agent_cfg["alpha"]
        self.gamma=agent_cfg["gamma"]
        self.epsilon=agent_cfg["epsilon_start"]
        self.epsilon_end=agent_cfg["epsilon_end"]
        self.epsilon_decay=agent_cfg["epsilon_decay"]
        self.num_actions=num_actions
        self.Q={}
        self.replay=ReplayBuffer(agent_cfg["replay_buffer_size"])
        self.batch_size=agent_cfg["batch_size"]

    def _q(self,state,action):
        return self.Q.get((state,action),0.0)

    def _max_q(self,state):
        return max(self._q(state,a) for a in range(self.num_actions))

    def _greedy(self,state):
        return max(range(self.num_actions),key=lambda a:self._q(state,a))

    def select_action(self,state):
        import random
        if random.random()<self.epsilon:
            return random.randrange(self.num_actions)
        return self._greedy(state)

    def store(self,s,a,r,ns,done):
        self.replay.push((s,a,r,ns,done))

    def learn(self):
        if len(self.replay)<self.batch_size:
            return
        for s,a,r,ns,done in self.replay.sample(self.batch_size):
            target=r if done else r+self.gamma*self._max_q(ns)
            old=self._q(s,a)
            self.Q[(s,a)]=old+self.alpha*(target-old)

    def decay_epsilon(self):
        self.epsilon=max(self.epsilon_end,self.epsilon*self.epsilon_decay)

    @property
    def exploration_rate(self):
        return round(self.epsilon,4)