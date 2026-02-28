# Multi-Cloud Orchestration — Results & Discussion

Short, paper-ready README containing figures, concise results, and LaTeX figure snippets you can copy directly into your research paper.

---

## Abstract

We evaluate a reinforcement learning (RL) approach (Double Q-Learning + UCB + prioritized replay + pre-training) for multi-cloud provider selection against a rule-based baseline across four scenarios (Cost-Focused, Performance-Focused, Reliability-Focused, Balanced). Experiments used 1,000 episodes per scenario with a 70/30 train/eval split. The RL agent improves latency and availability in multiple scenarios and achieves statistically significant gains in several comparison metrics while trading a modest increase in cost.

---

## Quick Summary

- ✅ RL outperforms rule-based in **Performance-Focused** (+1.72% reward) and **Reliability-Focused** (+0.12% reward).
- ⚠️ Rule-Based is slightly better at pure **Cost-Focused** optimization (lower average cost by ~2–8%).
- ✅ RL reduces latency up to **9.2%** (Performance-Focused).
- ✅ Statistical significance: **3/4 scenarios** (p < 0.05).

---

## Figures (inline for preview)

### Figure 1 — Learning Curves
![Learning Curves](learning_curves.png)
**Caption:** 50-episode moving average reward for RL vs Rule-Based across the four scenarios (Cost, Performance, Reliability, Balanced). RL converges after ~400–600 episodes and shows clear superiority in Performance-Focused and Reliability-Focused scenarios.

#### LaTeX snippet (copy into paper):
```
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.95\textwidth]{learning_curves.png}
  \caption{Learning curves (50-episode moving average) showing RL vs Rule-Based across four scenarios. RL converges and outperforms in Performance- and Reliability-focused settings.}
  \label{fig:learning_curves}
\end{figure}
```

---

### Figure 2 — Metrics Comparison (Cost / Latency / Availability)
![Metrics Comparison](metrics_comparison.png)
**Caption:** Side-by-side comparison of average cost, latency and availability for RL and Rule-Based across scenarios. RL consistently reduces latency at the expense of slightly higher cost.

#### LaTeX snippet:
```
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.95\textwidth]{metrics_comparison.png}
  \caption{Average cost, latency, and availability comparison between RL and rule-based baselines across scenarios. RL reduces latency notably in Performance-Focused tasks.}
  \label{fig:metrics_comparison}
\end{figure}
```

---

### Figure 3 — Cumulative Rewards
![Cumulative Rewards](cumulative_rewards.png)
**Caption:** Cumulative rewards over 1,000 episodes; RL shows accelerating improvement post-convergence in favorable scenarios (notably Performance-Focused).

#### LaTeX snippet:
```
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.95\textwidth]{cumulative_rewards.png}
  \caption{Cumulative reward trajectories over 1,000 episodes for RL and Rule-Based policies. RL accumulates more reward in scenarios where learning identifies better region-specific providers.}
  \label{fig:cumulative_rewards}
\end{figure}
```

---

### Figure 4 — Provider Distribution
![Provider Distribution](provider_distribution.png)
**Caption:** Provider selection distributions for RL vs Rule-Based. RL demonstrates more balanced selection across providers (higher entropy), while Rule-Based often concentrates on a single provider in cost-driven scenarios.

#### LaTeX snippet:
```
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.85\textwidth]{provider_distribution.png}
  \caption{Provider selection distributions showing RL's balanced usage vs Rule-Based biases. Higher entropy for RL suggests better diversity and reduced vendor lock-in.}
  \label{fig:provider_distribution}
\end{figure}
```

---

### Figure 5 — Overall Performance Summary
![Overall Performance Summary](overall_performance_summary.png)
**Caption:** Summary visualization of reward, cost, latency, and availability highlights where RL gains or trades off metrics compared to the baseline.

#### LaTeX snippet:
```
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.95\textwidth]{overall_performance_summary.png}
  \caption{Comprehensive performance summary of RL vs Rule-Based across scenarios. Indicates RL improvements (green) and RB advantages (red).}
  \label{fig:overall_summary}
\end{figure}
```

---

### Figure 6 — Epsilon Decay (Exploration)
![Epsilon Decay](epsilon_decay.png)
**Caption:** Exploration rate decays from 0.15 to ~0.01 over episodes; UCB encourages targeted exploration enabling faster discovery of high-value providers.

#### LaTeX snippet:
```
\begin{figure}[ht]
  \centering
  \includegraphics[width=0.6\textwidth]{epsilon_decay.png}
  \caption{Epsilon decay demonstrating reduced random exploration and transition to exploitation with UCB-driven targeted exploration.}
  \label{fig:epsilon_decay}
\end{figure}
```

---

## Paper-ready Results & Discussion (Concise)

- Results: RL improved latency (up to 9.2%) and availability (+0.04–0.09%) in key scenarios and achieved statistically significant improvements in three out of four scenarios (p < 0.05). Rule-Based retained a cost advantage in purely cost-focused workloads.

- Interpretation: RL learns region-specific patterns (Q-values per region ⨉ provider) and balances multi-objective rewards better than the global-average heuristic, which explains the latency and availability gains.

- Practical recommendation: Use RL for latency-sensitive, multi-region workloads or when conditions change over time. Use Rule-Based for one-off, short-term cost minimization or when interpretability is critical.

---

## Reproducibility & Files

- Key scripts: `run_simulation_dynamic.py`, `scraper.py`, `MultiCloud_Orchestration_Simulation.ipynb`
- Results and exports (included):
  - `simulation_results_summary.csv`
  - `detailed_episode_results_balanced.csv`
  - `learning_curves.png`, `metrics_comparison.png`, `cumulative_rewards.png`, `overall_performance_summary.png`, `provider_distribution.png`, `epsilon_decay.png`

To reproduce: install Python dependencies (see notebook), run `python run_simulation_dynamic.py` (or run the notebook) to regenerate figures.

---

## How to Paste into Your Paper (Copy & Paste Workflow)

1. Copy the relevant LaTeX snippet above for each figure (they are ready to paste into your LaTeX document).  
2. Put the PNG files in the same folder as your paper or change the paths accordingly.  
3. Use captions and figure labels as provided (e.g., `\label{fig:learning_curves}`) to reference in text ("see Fig. \ref{fig:learning_curves}").

---

## Contact

If you want a shorter version tailored to a specific conference format (ACM/IEEE/APA/Elsevier), tell me which format and I'll prepare it.

---

*Generated on: 2026-02-11*