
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

def run_simulation_dynamic(static_data, algorithm_type='RL', n_episodes=5000, user_priorities=None):
    q_table = collections.defaultdict(lambda: 0.5) # Optimistic initialization
    avg_rewards = []
    cumulative_reward = 0
    rewards_history = []
    
    # Hyperparameters
    exploration_rate = 1.0
    exploration_decay = 0.997 # Slower decay for longer simulation
    min_exploration_rate = 0.02
    learning_rate = 0.1
    discount_factor = 0.9
    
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
    
    for episode in range(n_episodes):
        # STRUCTURAL DRIFT: Every 500 episodes, the environment shifts against the static policy
        if episode > 0 and episode % 500 == 0:
            current_real_data = apply_drift(current_real_data, heuristic_policy, drift_strength=0.12)
        
        # State: Region
        state_idx = np.random.randint(0, len(current_real_data))
        state_row = current_real_data.iloc[state_idx]
        region = state_row['Region']
        
        # Action Selection
        possible_actions = current_real_data['Cloud Provider'].unique()
        if algorithm_type == 'RL':
            if np.random.rand() < exploration_rate:
                action = np.random.choice(possible_actions)
            else:
                qs = {prov: q_table.get((region, prov), 0.5) for prov in possible_actions}
                action = max(qs, key=qs.get)
        else:
            action = heuristic_policy[region]

        # Reward Calculation
        # Simulate fetching real-time data for the chosen provider in that region
        provider_perf = current_real_data[
            (current_real_data['Region'] == region) & 
            (current_real_data['Cloud Provider'] == action)
        ].sample(1).iloc[0] # Take a random sample to simulate variance
        
        # Calculate Reward (Higher is better)
        # We invert cost and latency checks so 1.0 is best, 0.0 is worst
        reward = (
            (1.0 - provider_perf['Norm_Cost']) * user_priorities['cost_weight'] +
            (1.0 - provider_perf['Norm_Latency']) * user_priorities['latency_weight'] +
            (provider_perf['Availability']) * user_priorities['availability_weight']
        )
        
        cumulative_reward += reward
        avg_rewards.append(cumulative_reward / (episode + 1))
        
        # RL Update
        if algorithm_type == 'RL':
            current_q = q_table[(region, action)]
            # Max Q for next state (simplified as next state is just another random region in this stateless formulation, 
            # but we can treat 'next state' as the best possible action in the SAME region for standard Q-Learning approximation or just bandit)
            # For Contextual Bandit, we just update based on reward.
            # Q(s,a) = Q(s,a) + alpha * (R - Q(s,a))
            new_q = current_q + learning_rate * (reward - current_q)
            q_table[(region, action)] = new_q
            
            exploration_rate = max(min_exploration_rate, exploration_rate * exploration_decay)

    return {
        'avg_reward': avg_rewards[-1],
        'history': avg_rewards
    }

# --- 4. RUN SCENARIOS ---
scenarios = {
    'Cost-Focused': {'cost_weight': 0.6, 'latency_weight': 0.2, 'availability_weight': 0.2},
    'Performance-Focused': {'cost_weight': 0.2, 'latency_weight': 0.6, 'availability_weight': 0.2},
    'Reliability-Focused': {'cost_weight': 0.2, 'latency_weight': 0.2, 'availability_weight': 0.6},
    'Balanced': {'cost_weight': 0.33, 'latency_weight': 0.33, 'availability_weight': 0.34}
}

print("\n--- SIMULATION RESULTS (DRIFTING ENVIRONMENT) ---")
print(f"{'Scenario':<25} | {'RL Reward':<10} | {'Rule Reward':<12} | {'Improvement':<12}")
print("-" * 65)

results_summary = []
all_histories = {}

for name, weights in scenarios.items():
    rl_res = run_simulation_dynamic(df, 'RL', 5000, weights)
    rule_res = run_simulation_dynamic(df, 'Rule-Based', 5000, weights)
    
    imp = ((rl_res['avg_reward'] - rule_res['avg_reward']) / rule_res['avg_reward']) * 100
    print(f"{name:<25} | {rl_res['avg_reward']:.4f}     | {rule_res['avg_reward']:.4f}       | {imp:+.2f}%")
    
    results_summary.append({
        'Scenario': name,
        'RL_Reward': rl_res['avg_reward'],
        'Rule_Reward': rule_res['avg_reward'],
        'Improvement_Percentage': imp
    })
    
    # Store history for plotting
    all_histories[name] = {
        'RL': rl_res['history'],
        'Rule': rule_res['history']
    }

# Save results to CSV
results_df = pd.DataFrame(results_summary)
results_df.to_csv('simulation_results_summary.csv', index=False)

# Save history to JSON for plotting
with open('simulation_history.json', 'w') as f:
    json.dump(all_histories, f)

print("\nSimulation complete. Results saved to 'simulation_results_summary.csv' and 'simulation_history.json'.")
