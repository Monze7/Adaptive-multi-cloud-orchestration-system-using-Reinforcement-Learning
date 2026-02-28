# 📐 Quick Reference: Formulas & Key Concepts

## Core Mathematical Formulas

### 1. Reward Function (The Most Important Formula)
```
R(s,a) = (1 - C_norm) × W_c + (1 - L_norm) × W_l + A × W_a
```

Where:
- `R(s,a)` = Reward for choosing action `a` in state `s`
- `C_norm` = Normalized Cost ∈ [0, 1] (0 = cheapest, 1 = most expensive)
- `L_norm` = Normalized Latency ∈ [0, 1] (0 = fastest, 1 = slowest)
- `A` = Availability ∈ [0, 1] (e.g., 0.9999 = 99.99% uptime)
- `W_c`, `W_l`, `W_a` = User-defined weights where `W_c + W_l + W_a = 1`

**Why this design?**
- We want LOW cost → use `(1 - C_norm)` so lower cost gives higher reward
- We want LOW latency → use `(1 - L_norm)` so lower latency gives higher reward
- We want HIGH availability → use `A` directly so higher availability gives higher reward

---

### 2. Q-Learning Update Rule
```
Q(s,a) ← Q(s,a) + α · [R - Q(s,a)]
```

Or equivalently:
```
Q_new(s,a) = (1 - α) · Q_old(s,a) + α · R
```

Where:
- `Q(s,a)` = Quality value of taking action `a` in state `s`
- `α` = Learning rate (0.1 in our implementation)
- `R` = Immediate reward received
- `s` = State (Geographic region: US, UK, India, Australia, Africa)
- `a` = Action (Cloud provider: AWS, Azure, GCP)

**What this means:**
The new Q-value is a weighted average of the old estimate and the new reward. Higher `α` means faster learning but more instability.

---

### 3. Epsilon-Greedy Exploration Strategy
```
Action = { random action,    with probability ε
         { argmax_a Q(s,a),  with probability 1-ε
```

**Epsilon Decay:**
```
ε_t = max(ε_min, ε_0 · decay^t)
```

In our code:
- `ε_0 = 1.0` (start with 100% exploration)
- `decay = 0.997` (decay factor per episode)
- `ε_min = 0.02` (always explore at least 2%)

---

### 4. Min-Max Normalization (Data Preprocessing)
```
X_norm = (X - X_min) / (X_max - X_min)
```

Applied to:
- Cost: $0.03-$0.17 → normalized to [0, 1]
- Latency: 20-180 ms → normalized to [0, 1]
- Availability: Already in [0.975, 0.9999] → divide by 100 to get [0, 1]

---

## Four Scenario Weight Configurations

| Scenario | W_cost | W_latency | W_availability | Use Case |
|----------|--------|-----------|----------------|----------|
| **Cost-Focused** | 0.6 | 0.2 | 0.2 | Budget-constrained startups |
| **Performance-Focused** | 0.2 | 0.6 | 0.2 | Gaming, real-time apps |
| **Reliability-Focused** | 0.2 | 0.2 | 0.6 | Banking, healthcare |
| **Balanced** | 0.33 | 0.33 | 0.34 | General enterprise |

---

## Example Calculations

### Example 1: Cost-Focused Scenario

**Scenario Parameters:**
- `W_c = 0.6`, `W_l = 0.2`, `W_a = 0.2`

**AWS in US Region:**
- Original Cost: $0.08 → Normalized: 0.357
- Original Latency: 45 ms → Normalized: 0.156
- Availability: 99.5% → 0.995

**Reward Calculation:**
```
R = (1 - 0.357) × 0.6 + (1 - 0.156) × 0.2 + 0.995 × 0.2
  = 0.643 × 0.6 + 0.844 × 0.2 + 0.995 × 0.2
  = 0.3858 + 0.1688 + 0.199
  = 0.7536
```

---

### Example 2: Q-Learning Update

**Initial State:**
- `Q(US, AWS) = 0.5` (initial optimistic value)
- Agent chooses AWS in US region
- Receives reward `R = 0.7536`
- Learning rate `α = 0.1`

**Q-Value Update:**
```
Q_new(US, AWS) = Q_old(US, AWS) + α × [R - Q_old(US, AWS)]
                = 0.5 + 0.1 × [0.7536 - 0.5]
                = 0.5 + 0.1 × 0.2536
                = 0.5 + 0.02536
                = 0.52536
```

After many episodes, `Q(US, AWS)` converges to the true expected reward (~0.75).

---

## Structural Drift Formula

Every 500 episodes, we apply drift to simulate changing cloud conditions:

**For providers favored by the heuristic:**
```
C_new = clip(C_old + drift_strength, 0, 1)
L_new = clip(L_old + drift_strength, 0, 1)
```

**For other providers:**
```
C_new = clip(C_old - drift_strength/2, 0, 1)
```

Where `drift_strength = 0.12` in our implementation.

**Effect:** Makes the static heuristic's choices worse, forcing adaptation.

---

## Performance Metrics

### 1. Average Reward
```
Avg_Reward = (1/N) Σ R_i
```
Where `N` = number of episodes

### 2. Improvement Percentage
```
Improvement = ((Reward_RL - Reward_Baseline) / Reward_Baseline) × 100%
```

### 3. Cumulative Reward
```
Cumulative_Reward_t = Σ_{i=1}^{t} R_i
```

---

## Statistical Significance Testing

We use **Welch's t-test** to verify that RL improvements are statistically significant:

```
t = (mean_RL - mean_RB) / sqrt((s_RL²/n_RL) + (s_RB²/n_RB))
```

Where:
- `mean_RL`, `mean_RB` = Mean rewards for RL and Rule-Based
- `s_RL`, `s_RB` = Standard deviations
- `n_RL`, `n_RB` = Sample sizes (typically 300 evaluation episodes each)

**Significance levels:**
- `p < 0.01`: Highly significant (99% confidence) ✅✅
- `p < 0.05`: Significant (95% confidence) ✅
- `p ≥ 0.05`: Not significant

---

## Algorithm Complexity

### Time Complexity

**Rule-Based:**
```
O(1) - constant time lookup
```

**Q-Learning:**
- **Update:** `O(1)` - single Q-table entry update
- **Action Selection:** `O(|A|)` where `|A|` = 3 providers
- **Total per episode:** `O(|A|)` ≈ `O(1)` for small action space

### Space Complexity

**Q-Table Size:**
```
O(|S| × |A|) = O(5 regions × 3 providers) = O(15)
```

Very efficient! This is why Q-Learning works well for this problem.

---

## Code Implementations

### Python: Reward Function
```python
def calculate_reward(provider_perf, weights):
    return (
        (1.0 - provider_perf['Norm_Cost']) * weights['cost_weight'] +
        (1.0 - provider_perf['Norm_Latency']) * weights['latency_weight'] +
        provider_perf['Availability'] * weights['availability_weight']
    )
```

### Python: Q-Learning Update
```python
def update_q_value(q_table, state, action, reward, alpha):
    current_q = q_table[(state, action)]
    new_q = current_q + alpha * (reward - current_q)
    q_table[(state, action)] = new_q
    return new_q
```

### Python: Epsilon-Greedy Action Selection
```python
def select_action(q_table, state, actions, epsilon):
    if np.random.rand() < epsilon:
        return np.random.choice(actions)  # Explore
    else:
        q_values = {a: q_table.get((state, a), 0.5) for a in actions}
        return max(q_values, key=q_values.get)  # Exploit
```

---

## Key Results to Memorize

| Scenario | RL Avg Reward | Rule Avg Reward | Improvement |
|----------|---------------|-----------------|-------------|
| Cost-Focused | 0.7288 | 0.3232 | **+125.5%** |
| Performance-Focused | 0.6358 | 0.3241 | **+96.2%** |
| Reliability-Focused | 0.8338 | 0.6585 | **+26.6%** |
| Balanced | 0.7278 | 0.4499 | **+61.8%** |

**Bottom Line:** RL outperforms rule-based by 26-125% across all scenarios!

---

## Hyperparameters Summary

| Parameter | Symbol | Value | Purpose |
|-----------|--------|-------|---------|
| Learning Rate | α | 0.1 | Controls learning speed |
| Discount Factor | γ | 0.9 | Future reward importance |
| Initial Exploration | ε₀ | 1.0 | Start with full exploration |
| Exploration Decay | - | 0.997 | Gradual shift to exploitation |
| Min Exploration | ε_min | 0.02 | Always explore a little |
| Episodes | N | 5000 | Training iterations |
| Drift Strength | - | 0.12 | Environment change magnitude |
| Drift Interval | - | 500 | Episodes between drifts |

---

## Quick Glossary

- **State (s)**: Geographic region where request originates
- **Action (a)**: Choice of cloud provider (AWS, Azure, GCP)
- **Reward (R)**: Goodness score for a provider choice
- **Q-Value**: Expected cumulative reward for state-action pair
- **Policy (π)**: Strategy for choosing actions (RL learns this)
- **Exploration**: Trying new, potentially better actions
- **Exploitation**: Using current best-known action
- **Concept Drift**: When the environment changes over time
- **Baseline**: Rule-based heuristic for comparison

---

## Equations for LaTeX (For Your Paper)

### Reward Function:
```latex
R(s,a) = (1 - C_{norm}) \cdot w_c + (1 - L_{norm}) \cdot w_l + A \cdot w_a
```

### Q-Learning Update:
```latex
Q(s,a) \leftarrow Q(s,a) + \alpha \left[ R - Q(s,a) \right]
```

### Epsilon-Greedy:
```latex
\pi(s) = \begin{cases}
\text{random action} & \text{with probability } \epsilon \\
\arg\max_a Q(s,a) & \text{with probability } 1-\epsilon
\end{cases}
```

### Min-Max Normalization:
```latex
X_{norm} = \frac{X - X_{min}}{X_{max} - X_{min}}
```

---

## Important Insights to Mention

1. **Why RL > Rule-Based?**
   - Adapts to changing environments (structural drift)
   - Learns region-specific patterns
   - Explores alternatives, avoiding local optima

2. **Why Structural Drift Matters?**
   - Real clouds change pricing dynamically
   - Network conditions fluctuate
   - Yesterday's best choice may be today's worst
   - Static rules can't adapt; RL can

3. **Practical Applications:**
   - Kubernetes multi-cloud scheduling
   - Serverless function routing
   - CDN selection
   - Database replica placement
   - Disaster recovery site selection

---

**Print this out and keep it handy during your review! 📄**
