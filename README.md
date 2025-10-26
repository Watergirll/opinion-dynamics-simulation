# 🧠 Opinion Dynamics Simulation

Simulation of collective opinion evolution on social networks  
using a **bounded-confidence model (Deffuant–Weisbuch)** with configurable topology and noise.

---

## 📘 Overview

This project studies how a group of agents adjust their opinions through repeated interactions with their neighbors.

Each agent holds an opinion \(x_i(t) \in [-1, 1]\).  
At each time step:
\[
x_i(t+1) = \mathrm{clip}\!\big((1-\alpha)x_i(t) + \alpha m_i(t) + \sigma \eta_i(t)\big)
\]
where:
- **α** – conformity rate (how much an agent moves toward the average of its neighbors)
- **ε** – bounded confidence threshold (interacts only if \(|x_i - x_j| \le ε\))
- **σ** – noise strength (randomness or external media influence)

---

## 🌐 Network Models Simulated

| Network Type | ε | σ | Observed Phenomenon |
| ------------- | - | - | ------------------- |
| Ring | 0.15 | 0.05 | Stable polarization (clusters) |
| Ring | 0.5 | 0.0 | Slow convergence to consensus |
| Complete | None | 0.0 | Instant global consensus |
| Erdős–Rényi | 0.25 | 0.0 | Local mini-consensus (fragments) |
| Watts–Strogatz | 0.25 | 0.0 | Partial consensus (shortcuts help) |
| Watts–Strogatz | 0.25 | 0.2 | Chaotic instability under noise |
| Erdős–Rényi | 0.5 | 0.1 | Dynamic, unstable consensus |

---

## 📊 Key Results

Below are selected simulations showing the diversity of outcomes depending on network structure and parameters.

### 🌀 Ring Network — Polarization in Local Clusters
<img src="docs/figures/ring_alpha025_eps015_sigma005.png" width="720">
> Low tolerance (ε=0.15) leads to strong fragmentation — opinions split into stable local groups.

---

### 🌗 Ring Network — Gradual Consensus
<img src="docs/figures/ring_alpha025_eps05_sigma00.png" width="720">
> With higher tolerance (ε=0.5), the clusters merge slowly and opinions converge globally.

---

### ⚡ Complete Graph — Instant Consensus
<img src="docs/figures/complete_alpha03_epsNone_sigma00.png" width="720">
> When everyone interacts with everyone, all opinions merge in only a few steps.

---

### 🌐 Erdős–Rényi — Local Mini-Consensus
<img src="docs/figures/er_alpha025_eps025_sigma00.png" width="720">
> Random connections create multiple small communities with internal consensus.

---

### 🕸️ Watts–Strogatz — Partial Global Consensus
<img src="docs/figures/ws_alpha025_eps025_sigma00.png" width="720">
> Shortcuts accelerate convergence while keeping some local diversity.

---

### 🌪️ Watts–Strogatz with Noise — Chaotic Phase
<img src="docs/figures/ws_alpha025_eps025_sigma02.png" width="720">
> Strong noise (\(σ=0.2\)) destroys stability — opinions fluctuate randomly.

---

## 🧩 Technologies

- Python 3.11  
- NumPy, Matplotlib  
- LaTeX (Overleaf for documentation)  
- Git + GitHub for version control  

---

## 📄 Documentation

Full scientific report available in  
[`docs/report.pdf`](docs/report.pdf)

---

## 📚 References
- Deffuant, G., Neau, D., Amblard, F., & Weisbuch, G. (2000). *Mixing beliefs among interacting agents.*  
  Advances in Complex Systems, 3(01n04), 87–98.
- Castellano, C., Fortunato, S., & Loreto, V. (2009). *Statistical physics of social dynamics.*  
  Reviews of Modern Physics, 81(2), 591.

---

## 👩‍💻 Author

**Teodora-Ioana Popa**  
Faculty of Mathematics and Informatics, University of Bucharest  
2025 — Simulation of Opinion Dynamics on Social Graphs  
License: [MIT](LICENSE)
