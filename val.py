import subprocess,sys

commodities=["electronics","grocery","fashion","furniture"]

for com in commodities:
    qtable=f"qtable_{com}.json"
    print(f"\n{'='*50}")
    print(f"TRAINING: {com.upper()}")
    print('='*50)
    subprocess.run([sys.executable,"train.py","--commodity",com,"--episodes","500","--output",qtable],check=True)
    print(f"\nEVALUATING: {com.upper()}")
    print('='*50)
    subprocess.run([sys.executable,"evaluate.py","--commodity",com,"--qtable",qtable],check=True)

print(f"\n{'='*50}")
print("ALL DONE")
print('='*50)