
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import json

# Set style for academic paper
plt.style.use('seaborn-v0_8-paper')
sns.set_palette("colorblind")
plt.rcParams['font.family'] = 'serif'

# Load data
df = pd.read_csv('simulation_results_summary.csv')
with open('simulation_history.json', 'r') as f:
    history = json.load(f)

# --- FIGURE 1: Bar Chart Comparison ---
plt.figure(figsize=(10, 6))
x = list(df['Scenario'])
rl_rewards = list(df['RL_Reward'])
rule_rewards = list(df['Rule_Reward'])

x_axis = range(len(x))
width = 0.35

plt.bar([i - width/2 for i in x_axis], rl_rewards, width, label='RL Agent')
plt.bar([i + width/2 for i in x_axis], rule_rewards, width, label='Heuristic (Baseline)')

plt.xlabel('Scenario', fontsize=12)
plt.ylabel('Average Cumulative Reward', fontsize=12)
plt.title('Comparison of RL vs Heuristic Approach Across Scenarios', fontsize=14)
plt.xticks(x_axis, x)
plt.legend()
plt.grid(axis='y', linestyle='--', alpha=0.7)

plt.tight_layout()
plt.savefig('comparison_bar_chart.png', dpi=300)
print("Saved comparison_bar_chart.png")

# --- FIGURE 2: Learning Curve (Balanced Scenario) ---
plt.figure(figsize=(10, 6))
scenario = 'Balanced'

rl_hist = history[scenario]['RL']
rule_hist = history[scenario]['Rule']

# Plot every 50th point to avoid clutter, or a rolling average
window = 50
episodes = range(0, len(rl_hist), window)
rl_smooth = [rl_hist[i] for i in episodes]
rule_smooth = [rule_hist[i] for i in episodes]

plt.plot(episodes, rl_smooth, label='RL Agent', linewidth=2)
plt.plot(episodes, rule_smooth, label='Heuristic (Baseline)', linestyle='--', linewidth=2)

# Mark drift points
for drift_point in range(0, 5001, 500):
    if drift_point > 0:
        plt.axvline(x=drift_point, color='gray', linestyle=':', alpha=0.5)

plt.annotate('Structural Drift', xy=(500, 0.5), xytext=(600, 0.45),
             arrowprops=dict(facecolor='black', shrink=0.05))

plt.xlabel('Episodes', fontsize=12)
plt.ylabel('Average Cumulative Reward', fontsize=12)
plt.title(f'Learning Curve: RL vs Baseline ({scenario} Scenario)', fontsize=14)
plt.legend()
plt.grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()
plt.savefig('learning_curve_balanced.png', dpi=300)
print("Saved learning_curve_balanced.png")
