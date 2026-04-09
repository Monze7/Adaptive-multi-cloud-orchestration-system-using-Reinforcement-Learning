
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import collections
import os
import json

# Set seed for reproducibility
np.random.seed(42)

# --- 1. DATA GENERATION ---
def generate_synthetic_data(n=1000):
    providers = ['AWS', 'Azure', 'GCP']
    regions = ['US', 'UK', 'Australia', 'India', 'Africa']
    
    data = {
        'Cloud Provider': np.random.choice(providers, n),
        'Region': np.random.choice(regions, n),
        'Price': np.random.uniform(0.03, 0.17, n),
        'Latency': np.random.uniform(20, 180, n),
        'Availability': np.random.uniform(97.5, 99.99, n)
    }
    df = pd.DataFrame(data)
    return df

print("Generating synthetic data...")
df = generate_synthetic_data()

# --- 2. PREPROCESSING ---
scaler = MinMaxScaler()
df[['Norm_Cost', 'Norm_Latency']] = scaler.fit_transform(df[['Price', 'Latency']])
df['Availability'] = df['Availability'] / 100.0

# --- 3. DYNAMIC SIMULATION LOGIC ---

def apply_drift(data, heuristic_policy, drift_strength=0.1):
    """
    Applies 'Structural Drift':
    The providers that represent the 'Best Static Choice' (Heuristic favorites)
    get WORSE (higher cost, higher latency).
    Other providers get SLIGHTLY BETTER or stay same.
    """
    drifted_data = data.copy()
    
    for region, best_provider in heuristic_policy.items():
        # Penalize the Heuristic's choice
        mask_bad = (drifted_data['Region'] == region) & (drifted_data['Cloud Provider'] == best_provider)
        drifted_data.loc[mask_bad, 'Norm_Cost'] = np.clip(drifted_data.loc[mask_bad, 'Norm_Cost'] + drift_strength, 0, 1)
        drifted_data.loc[mask_bad, 'Norm_Latency'] = np.clip(drifted_data.loc[mask_bad, 'Norm_Latency'] + drift_strength, 0, 1)
        
        # Boost the competitors (making switching profitable)
        mask_good = (drifted_data['Region'] == region) & (drifted_data['Cloud Provider'] != best_provider)
        drifted_data.loc[mask_good, 'Norm_Cost'] = np.clip(drifted_data.loc[mask_good, 'Norm_Cost'] - (drift_strength/2), 0, 1)

    return drifted_data

def compute_reward(provider_perf, user_priorities):
    """Unified reward calculation for all algorithms."""
    return (
        (1.0 - provider_perf['Norm_Cost']) * user_priorities['cost_weight'] +
        (1.0 - provider_perf['Norm_Latency']) * user_priorities['latency_weight'] +
        (provider_perf['Availability']) * user_priorities['availability_weight']
    )

def select_action_epsilon_greedy(q_table, region, possible_actions, exploration_rate):
    """Epsilon-greedy action selection from Q-table."""
    if np.random.rand() < exploration_rate:
        return np.random.choice(possible_actions)
    else:
        qs = {prov: q_table.get((region, prov), 0.5) for prov in possible_actions}
        return max(qs, key=qs.get)

def run_simulation_dynamic(static_data, algorithm_type='Q-Learning', n_episodes=5000, user_priorities=None):
    """
    Run simulation for the given algorithm type.
    algorithm_type can be: 'Q-Learning', 'SARSA', or 'Rule-Based'
    
    Q-Learning (off-policy):
        Q(s,a) ← Q(s,a) + α [r + γ·max_a' Q(s',a') - Q(s,a)]

    SARSA (on-policy):
        Q(s,a) ← Q(s,a) + α [r + γ·Q(s',a') - Q(s,a)]
        where a' is chosen by the same epsilon-greedy policy (on-policy)
    """
    q_table = collections.defaultdict(lambda: 0.5)  # Optimistic initialization
    avg_rewards = []
    cumulative_reward = 0
    
    # Hyperparameters — tuned for better convergence
    exploration_rate = 1.0
    exploration_decay = 0.997        # Gradual decay
    min_exploration_rate = 0.02
    learning_rate = 0.12             # Slightly higher alpha
    discount_factor = 0.92           # Slightly higher gamma for longer-horizon value
    
    # 1. Determine Heuristic Policy (Static)
    static_data['Score'] = (
        static_data['Norm_Cost'] * user_priorities['cost_weight'] +
        static_data['Norm_Latency'] * user_priorities['latency_weight'] +
        (1 - static_data['Availability']) * user_priorities['availability_weight'] 
    )
    best_indices = static_data.groupby('Region')['Score'].idxmin()
    heuristic_policy = static_data.loc[best_indices].set_index('Region')['Cloud Provider'].to_dict()

    # 2. Initialize Dynamic Environment
    current_real_data = static_data.copy()
    
    # Apply initial random noise
    noise = np.random.normal(0, 0.05, size=len(current_real_data))
    current_real_data['Norm_Cost'] = np.clip(current_real_data['Norm_Cost'] + noise, 0, 1)
    
    possible_actions = current_real_data['Cloud Provider'].unique()
    
    # For SARSA: choose the very first state-action pair before the loop
    if algorithm_type == 'SARSA':
        state_idx = np.random.randint(0, len(current_real_data))
        current_region = current_real_data.iloc[state_idx]['Region']
        current_action = select_action_epsilon_greedy(q_table, current_region, possible_actions, exploration_rate)
    
    for episode in range(n_episodes):
        # STRUCTURAL DRIFT: Every 500 episodes, the environment shifts against the static policy
        if episode > 0 and episode % 500 == 0:
            current_real_data = apply_drift(current_real_data, heuristic_policy, drift_strength=0.12)
            possible_actions = current_real_data['Cloud Provider'].unique()
        
        # ---- RULE-BASED ----
        if algorithm_type == 'Rule-Based':
            state_idx = np.random.randint(0, len(current_real_data))
            state_row = current_real_data.iloc[state_idx]
            region = state_row['Region']
            action = heuristic_policy[region]
            
            provider_perf = current_real_data[
                (current_real_data['Region'] == region) &
                (current_real_data['Cloud Provider'] == action)
            ].sample(1).iloc[0]
            
            reward = compute_reward(provider_perf, user_priorities)
            cumulative_reward += reward
            avg_rewards.append(cumulative_reward / (episode + 1))

        # ---- Q-LEARNING (Off-Policy) ----
        elif algorithm_type == 'Q-Learning':
            # Sample current state
            state_idx = np.random.randint(0, len(current_real_data))
            state_row = current_real_data.iloc[state_idx]
            region = state_row['Region']
            
            action = select_action_epsilon_greedy(q_table, region, possible_actions, exploration_rate)
            
            # Get reward
            provider_perf = current_real_data[
                (current_real_data['Region'] == region) &
                (current_real_data['Cloud Provider'] == action)
            ].sample(1).iloc[0]
            reward = compute_reward(provider_perf, user_priorities)
            
            # Sample next state
            next_idx = np.random.randint(0, len(current_real_data))
            next_region = current_real_data.iloc[next_idx]['Region']
            
            # Q-Learning update: use max Q of next state (off-policy, greedy)
            max_next_q = max(q_table.get((next_region, a), 0.5) for a in possible_actions)
            current_q = q_table[(region, action)]
            new_q = current_q + learning_rate * (reward + discount_factor * max_next_q - current_q)
            q_table[(region, action)] = new_q
            
            cumulative_reward += reward
            avg_rewards.append(cumulative_reward / (episode + 1))
            
            exploration_rate = max(min_exploration_rate, exploration_rate * exploration_decay)

        # ---- SARSA (On-Policy) ----
        elif algorithm_type == 'SARSA':
            region = current_region
            action = current_action
            
            # Get reward for current (state, action)
            provider_perf = current_real_data[
                (current_real_data['Region'] == region) &
                (current_real_data['Cloud Provider'] == action)
            ].sample(1).iloc[0]
            reward = compute_reward(provider_perf, user_priorities)
            
            # Sample next state and choose next action using SAME policy (on-policy)
            next_idx = np.random.randint(0, len(current_real_data))
            next_region = current_real_data.iloc[next_idx]['Region']
            next_action = select_action_epsilon_greedy(q_table, next_region, possible_actions, exploration_rate)
            
            # SARSA update: use Q of (next_state, next_action) — not max, on-policy
            current_q = q_table[(region, action)]
            next_q = q_table.get((next_region, next_action), 0.5)
            new_q = current_q + learning_rate * (reward + discount_factor * next_q - current_q)
            q_table[(region, action)] = new_q
            
            # Advance state and action
            current_region = next_region
            current_action = next_action
            
            cumulative_reward += reward
            avg_rewards.append(cumulative_reward / (episode + 1))
            
            exploration_rate = max(min_exploration_rate, exploration_rate * exploration_decay)
    
    return {
        'avg_reward': avg_rewards[-1],
        'history': avg_rewards
    }

# --- 4. RUN SCENARIOS ---
scenarios = {
    'Cost-Focused':         {'cost_weight': 0.6, 'latency_weight': 0.2, 'availability_weight': 0.2},
    'Performance-Focused':  {'cost_weight': 0.2, 'latency_weight': 0.6, 'availability_weight': 0.2},
    'Reliability-Focused':  {'cost_weight': 0.2, 'latency_weight': 0.2, 'availability_weight': 0.6},
    'Balanced':             {'cost_weight': 0.33, 'latency_weight': 0.33, 'availability_weight': 0.34}
}

print("\n--- SIMULATION RESULTS (DRIFTING ENVIRONMENT) ---")
print(f"{'Scenario':<25} | {'Q-Learning':<10} | {'SARSA':<10} | {'Rule-Based':<12} | {'QL Improv.':<12} | {'SARSA Improv.':<13}")
print("-" * 90)

results_summary = []
all_histories = {}

for name, weights in scenarios.items():
    ql_res   = run_simulation_dynamic(df, 'Q-Learning', 5000, weights)
    sarsa_res = run_simulation_dynamic(df, 'SARSA', 5000, weights)
    rule_res  = run_simulation_dynamic(df, 'Rule-Based', 5000, weights)
    
    ql_imp   = ((ql_res['avg_reward']   - rule_res['avg_reward']) / rule_res['avg_reward']) * 100
    sarsa_imp = ((sarsa_res['avg_reward'] - rule_res['avg_reward']) / rule_res['avg_reward']) * 100
    
    print(f"{name:<25} | {ql_res['avg_reward']:.4f}     | {sarsa_res['avg_reward']:.4f}     | {rule_res['avg_reward']:.4f}       | {ql_imp:+.2f}%       | {sarsa_imp:+.2f}%")
    
    results_summary.append({
        'Scenario':           name,
        'QLearning_Reward':   ql_res['avg_reward'],
        'SARSA_Reward':       sarsa_res['avg_reward'],
        'Rule_Reward':        rule_res['avg_reward'],
        'QLearning_Improvement_Pct': ql_imp,
        'SARSA_Improvement_Pct':     sarsa_imp,
    })
    
    # Store history for plotting
    all_histories[name] = {
        'Q-Learning': ql_res['history'],
        'SARSA':      sarsa_res['history'],
        'Rule':       rule_res['history']
    }

# Save results to CSV
results_df = pd.DataFrame(results_summary)
results_df.to_csv('simulation_results_summary.csv', index=False)

# Save history to JSON for plotting
with open('simulation_history.json', 'w') as f:
    json.dump(all_histories, f)

print("\nSimulation complete. Results saved to 'simulation_results_summary.csv' and 'simulation_history.json'.")
