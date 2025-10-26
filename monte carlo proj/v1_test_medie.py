# model_minimal.py
import numpy as np

def init_opinions(n, seed=0):
    rng = np.random.default_rng(seed)
    # opinii inițiale uniform în [-1, 1]
    return rng.uniform(-1, 1, size=n)

def step_fully_connected(x, alpha):
    """
    Un pas de actualizare într-o rețea completă (toată lumea influențează pe toată lumea).
    x: vectorul opiniilor, shape (n,)
    alpha: forța conformismului în [0,1]
    """
    mean_all = np.mean(x)
    # fiecare se mișcă spre media globală
    x_next =  (1 - alpha) * x + alpha * mean_all
    return np.clip(x_next, -1, 1)

def run_sim(n=50, steps=50, alpha=0.2, seed=0):
    x = init_opinions(n, seed)
    history = [x.copy()]
    for _ in range(steps):
        x = step_fully_connected(x, alpha)
        history.append(x.copy())
    return np.array(history)  # shape: (steps+1, n)

if __name__ == "__main__":
    hist = run_sim(n=20, steps=40, alpha=0.3, seed=9)
    # câteva observații simple
    last = hist[-1]
    print(f"Media finală: {last.mean():.3f}, varianța finală: {last.var():.4f}")
