import random

class ReplayBuffer:
    def __init__(self,max_size):
        self.max_size=max_size
        self.buffer=[]
        self.ptr=0

    def push(self,transition):
        if len(self.buffer)<self.max_size:
            self.buffer.append(transition)
        else:
            self.buffer[self.ptr]=transition
            self.ptr=(self.ptr+1)%self.max_size

    def sample(self,n):
        return random.sample(self.buffer,min(n,len(self.buffer)))

    def __len__(self):
        return len(self.buffer)