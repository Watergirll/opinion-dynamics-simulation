import numpy as np
import matplotlib.pyplot as plt

# credintele initiale ale fiecarui membru al populatiei
def init_opinions(n, seed=0):
    rng = np.random.default_rng(seed)
    # opinii inițiale uniform în [-1, 1]
    return rng.uniform(-1, 1, size=n)

# descrierea lumilor pe care vreau sa le simulez

# 1. lant cerc
def make_ring_graph(n: int) -> list[list[int]]:
    """Inel: fiecare i are vecinii (i-1)%n si (i+1)%n."""
    neighbors = [[] for _ in range(n)]
    for i in range(n):
        neighbors[i].append((i - 1) % n)
        neighbors[i].append((i + 1) % n)
    return neighbors


# 2. complete 
def make_complete_graph(n: int) -> list[list[int]]:
    """Complet: toti cu toti (fara self)"""
    return [[j for j in range(n) if j != i] for i in range(n)]


# 3. Erdos-Renyi - G(n, p) - aleator 
'''
    P este prob ca muchia sa existe. 
    P mic -> graf rar
    P suficient -> componenta creste -> consens mai usor
'''

def make_erdos_renyi(n: int, p: float, seed: int | None = None) -> list[list[int]]:
    """ER neorientat: pentru fiecare pereche (i<j) adăugăm muchie cu prob. p."""
    rng = np.random.default_rng(seed)
    neighbors = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                neighbors[i].append(j)
                neighbors[j].append(i)
    return neighbors

# 4. Watts–Strogatz (small-world)
'''
    Pornești dintr-un inel k-regulat (fiecare are k/2 vecini pe stânga + k/2 pe dreapta), 
    apoi re-cablezi fiecare muchie din „dreapta” cu probabilitatea beta către un nod aleator.

    Rezultă: drumuri scurte + clustering mare → realist social: bule + shortcut-uri.
'''

def make_watts_strogatz(n: int, k: int, beta: float, seed: int | None = None) -> list[list[int]]:
    """WS simplificat: ring k-regulat (k par), apoi rewire pe muchiile 'din dreapta' cu prob. beta."""
    assert k % 2 == 0 and 0 <= k < n, "k trebuie par și < n"
    rng = np.random.default_rng(seed)

    # 1) ring-lattice k-regulat
    neighbors = [[] for _ in range(n)]
    half = k // 2
    for i in range(n):
        for d in range(1, half + 1):
            j = (i + d) % n
            neighbors[i].append(j)
            neighbors[j].append(i)

    # 2) rewire pentru muchiile 'din dreapta' (evităm dubluri)
    for i in range(n):
        for d in range(1, half + 1):
            j = (i + d) % n
            if rng.random() < beta:
                # scoate i<->j
                if j in neighbors[i]: neighbors[i].remove(j)
                if i in neighbors[j]: neighbors[j].remove(i)
                # alege țintă nouă t (fără self și fără dublură)
                candidates = [t for t in range(n) if t != i and t not in neighbors[i]]
                if candidates:
                    t = int(rng.choice(candidates))
                    neighbors[i].append(t)
                    neighbors[t].append(i)
                else:
                    # fallback: pune la loc i<->j ca să rămână gradul
                    neighbors[i].append(j)
                    neighbors[j].append(i)

    return neighbors


# cum rulez un pas pe graf

def step_on_graph_bc_noise(x, neighbors, alpha, epsilon=None, sigma=0.0, rng=None):
    """
    Un pas de update cu:
      - epsilon: bounded-confidence (ia în considerare doar vecinii cu |xj - xi| <= epsilon)
      - sigma: zgomot gaussian (N(0,1)) scalat de sigma
    Dacă epsilon este None -> folosește toți vecinii (ca în modelul simplu).
    Dacă un nod nu are vecini valizi -> păstrează opinia (fără zgomot).
    Rezultatul este 'clip-uit' în [-1, 1].
    """
    if rng is None:
        rng = np.random.default_rng()

    n = len(x)
    x_next = np.empty_like(x)

    for i in range(n):
        neigh = neighbors[i]
        if epsilon is None:
            valid = neigh
        else:
            valid = [j for j in neigh if abs(x[j] - x[i]) <= epsilon]

        if valid:
            m = float(np.mean(x[valid]))
            noise = float(rng.normal(0.0, 1.0)) if sigma > 0 else 0.0
            x_next[i] = (1 - alpha) * x[i] + alpha * m + sigma * noise
        else:
            x_next[i] = x[i]

    return np.clip(x_next, -1.0, 1.0) # in caz ca din cauza '+ sigma * noise' depasim [-1, 1], sa taie la loc in [-1, 1] 

""" SIMULATORUL :"""
def run_sim_graph(n=50, steps=80, alpha=0.2, graph_type="ring", seed=0,
                  epsilon=None, sigma=0.0):
    x = init_opinions(n, seed)
    if graph_type == "ring":
        neighbors = make_ring_graph(n)
    elif graph_type == "er":
        neighbors = make_erdos_renyi(n, p=0.07, seed=seed)
    elif graph_type == "complete":
        neighbors = make_complete_graph(n)
    elif graph_type == "ws":
        neighbors = make_watts_strogatz(n, k=6, beta=0.15, seed=seed)
    else:
        raise ValueError("graph_type should be 'ring'|'er'|'complete'|'ws'")

    history = [x.copy()]
    rng = np.random.default_rng(seed)
    for _ in range(steps):
        x = step_on_graph_bc_noise(x, neighbors, alpha,
        epsilon=epsilon, sigma=sigma, rng=rng)
        history.append(x.copy())
    return np.array(history), neighbors

# plotam rezultatele 
def plot_summary(history, sample_agents=20, bins=30, title=None):
    """
    2x2:
      (1) traiectorii pentru câțiva agenți
      (2) varianța în timp
      (3) spread (max-min) în timp
      (4) histograma opiniei finale
    """
    H = history
    steps_plus, n = H.shape
    idx = np.linspace(0, n-1, min(sample_agents, n), dtype=int)

    vars_ = np.var(H, axis=1)
    spreads = H.max(axis=1) - H.min(axis=1)

    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    if title:
        fig.suptitle(title)

    ax = axes[0,0]
    for i in idx:
        ax.plot(H[:, i], lw=1)
    ax.set_title("Traiectorii (sample)")
    ax.set_xlabel("timp"); ax.set_ylabel("opinie")
    ax.set_ylim(-1.05, 1.05)

    ax = axes[0,1]
    ax.plot(vars_, lw=2)
    ax.set_title("Varianță în timp")
    ax.set_xlabel("timp"); ax.set_ylabel("Var(x)")

    ax = axes[1,0]
    ax.plot(spreads, lw=2)
    ax.set_title("Împrăștiere (max - min)")
    ax.set_xlabel("timp"); ax.set_ylabel("max-min")

    ax = axes[1,1]
    ax.hist(H[-1], bins=bins)
    ax.set_title("Distribuție finală")
    ax.set_xlabel("opinie"); ax.set_ylabel("count")

    fig.tight_layout()
    plt.show()

if __name__ == "__main__":

    # # ===============================
    # # Scenariul A: RING — polarizare si bule de opinie
    # # ===============================
    # # ε mic => individul se uita doar la vecinii foarte apropiati in opinie
    # # σ mic => interactiuni relativ stabile, dar nu complet deterministe
    # hist, _ = run_sim_graph(
    #     n=150, steps=250, alpha=0.25,
    #     graph_type="ring", seed=7,
    #     epsilon=0.15, sigma=0.05
    # )
    # plot_summary(hist, title="RING — alpha=0.25, epsilon=0.15, sigma=0.05")

    # # ===============================
    # # Scenariul B: RING — toleranta mai mare, apropiere spre consens
    # # ===============================
    # hist, _ = run_sim_graph(
    #     n=150, steps=250, alpha=0.25,
    #     graph_type="ring", seed=7,
    #     epsilon=0.5, sigma=0.0
    # )
    # plot_summary(hist, title="RING — alpha=0.25, epsilon=0.5, sigma=0.0")

    # # ===============================
    # # Scenariul C: COMPLETE — consens global rapid
    # # ===============================
    # # toata lumea comunica cu toata lumea, deci se formeaza consens
    # hist, _ = run_sim_graph(
    #     n=150, steps=200, alpha=0.3,
    #     graph_type="complete", seed=7,
    #     epsilon=None, sigma=0.0
    # )
    # plot_summary(hist, title="COMPLETE — alpha=0.3, epsilon=None, sigma=0.0")

    # # ===============================
    # # Scenariul D: ERDOS–RENYI — sub pragul de conectivitate
    # # ===============================
    # # multi indivizi raman izolati, deci mai multe mini-consensuri
    # hist, _ = run_sim_graph(
    #     n=150, steps=250, alpha=0.25,
    #     graph_type="er", seed=7,
    #     epsilon=0.25, sigma=0.0
    # )
    # plot_summary(hist, title="ER — alpha=0.25, epsilon=0.25, sigma=0.0")

    # # ===============================
    # # Scenariul E: WATTS–STROGATZ — efectul scurtaturilor
    # # ===============================
    # # beta mare => retea mai “globala” => consens mai rapid
    # hist, _ = run_sim_graph(
    #     n=150, steps=250, alpha=0.25,
    #     graph_type="ws", seed=7,
    #     epsilon=0.25, sigma=0.0
    # )
    # plot_summary(hist, title="WS — alpha=0.25, epsilon=0.25, sigma=0.0")

    # # ===============================
    # # Scenariul F: WATTS–STROGATZ cu zgomot — haos informatic
    # # ===============================
    # # adaugam sigma mare pentru a simula o lume cu influente media puternice
    # hist, _ = run_sim_graph(
    #     n=150, steps=250, alpha=0.25,
    #     graph_type="ws", seed=7,
    #     epsilon=0.25, sigma=0.2
    # )
    # plot_summary(hist, title="WS — alpha=0.25, epsilon=0.25, sigma=0.2")


    # # ===============================
    # # Scenariul G: ERDOS–RENYI 
    # # ===============================
    # # multi indivizi raman izolati, deci mai multe mini-consensuri
    # hist, _ = run_sim_graph(
    #     n=150, steps=400, alpha=0.25,
    #     graph_type="er", seed=7,
    #     epsilon=0.5, sigma=0.1
    # )
    # plot_summary(hist, title="ER — alpha=0.25, epsilon=0.5, sigma=0.1")

    # ===============================
    # Scenariul A: RING — polarizare si bule de opinie
    # ===============================
    # ε mic => individul se uita doar la vecinii foarte apropiati in opinie
    # σ mic => interactiuni relativ stabile, dar nu complet deterministe
    hist, _ = run_sim_graph(
        n=150, steps=300, alpha=0.5,
        graph_type="ring", seed=7,
        epsilon=0.5, sigma=0.05
    )
    plot_summary(hist, title="RING — alpha=0.5, epsilon=0.15, sigma=0.05")