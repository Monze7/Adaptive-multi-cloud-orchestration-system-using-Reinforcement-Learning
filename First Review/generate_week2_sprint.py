
"""
Generate Week 2 Sprint Retrospective Excel file
for Adaptive Multi-Cloud Orchestration System using RL
Matches the exact format of Sprint Retro week 1.xlsx
"""

import openpyxl
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()

# ──────────────────────────────────────────────
# Sheet 1: Sprint Planning – Week 2
# ──────────────────────────────────────────────
ws_plan = wb.active
ws_plan.title = "Sprint Planning Week 2"

BLUE_DARK  = "1F3864"   # header bg
BLUE_MID   = "2E75B6"   # sub-header bg
BLUE_LIGHT = "D6E4F0"   # alternating row
WHITE      = "FFFFFF"
YELLOW     = "FFF2CC"
GREEN_DARK = "375623"
GREEN_FILL = "E2EFDA"
ORANGE     = "F4B942"

thin = Side(style="thin", color="000000")
medium = Side(style="medium", color="000000")
full_border = Border(left=thin, right=thin, top=thin, bottom=thin)
medium_border = Border(left=medium, right=medium, top=medium, bottom=medium)

def cell_style(ws, row, col, value="", bold=False, italic=False,
               bg=None, font_color="000000", size=11,
               halign="center", valign="center", wrap=True, border=True):
    c = ws.cell(row=row, column=col, value=value)
    c.font = Font(bold=bold, italic=italic, color=font_color,
                  size=size, name="Calibri")
    if bg:
        c.fill = PatternFill("solid", fgColor=bg)
    c.alignment = Alignment(horizontal=halign, vertical=valign,
                            wrap_text=wrap)
    if border:
        c.border = full_border
    return c

# ---------- Title Row ----------
ws_plan.merge_cells("A1:G1")
t = ws_plan["A1"]
t.value = "SPRINT PLANNING – WEEK 2"
t.font = Font(bold=True, size=16, color=WHITE, name="Calibri")
t.fill = PatternFill("solid", fgColor=BLUE_DARK)
t.alignment = Alignment(horizontal="center", vertical="center")
t.border = medium_border
ws_plan.row_dimensions[1].height = 36

# ---------- Project Info Row ----------
ws_plan.merge_cells("A2:G2")
info = ws_plan["A2"]
info.value = ("Project: Adaptive Multi-Cloud Orchestration System using RL  |  "
              "Sprint Duration: Week 2  |  Sprint Goal: Dataset Acquisition & Model Setup")
info.font = Font(bold=True, size=11, color=WHITE, name="Calibri")
info.fill = PatternFill("solid", fgColor=BLUE_MID)
info.alignment = Alignment(horizontal="center", vertical="center")
info.border = full_border
ws_plan.row_dimensions[2].height = 22

# ---------- Column Headers ----------
headers = ["Story ID", "User Story / Task", "Description",
           "Priority", "Estimated Effort (hrs)", "Assignee", "Status"]
for ci, h in enumerate(headers, 1):
    c = ws_plan.cell(row=3, column=ci, value=h)
    c.font = Font(bold=True, size=11, color=WHITE, name="Calibri")
    c.fill = PatternFill("solid", fgColor=BLUE_MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = full_border
ws_plan.row_dimensions[3].height = 28

# ---------- Sprint Backlog Items ----------
backlog = [
    ("W2-01",
     "Identify & collect cloud performance datasets",
     "Search Kaggle, UCI, AWS/Azure/GCP public datasets, and academic repos "
     "for real cloud performance data (cost, latency, availability). "
     "Document each source with license and relevance.",
     "Critical", 6, "Team Lead", "Done"),

    ("W2-02",
     "Evaluate dataset suitability & select primary dataset",
     "Assess each candidate dataset for completeness, label quality, "
     "temporal coverage, and alignment with project metrics. "
     "Select the primary dataset or confirm synthetic generation.",
     "Critical", 4, "Data Engineer", "Done"),

    ("W2-03",
     "Data cleaning & preprocessing pipeline",
     "Handle missing values, remove duplicates, normalize cost and latency "
     "to [0,1] using Min-Max scaling. Encode categorical variables "
     "(provider, region). Save cleaned CSV.",
     "High", 5, "Data Engineer", "Done"),

    ("W2-04",
     "Exploratory Data Analysis (EDA)",
     "Generate distribution plots, correlation heatmaps, "
     "provider-vs-region box plots. Identify outliers and data skew. "
     "Summarize insights in notebook markdown cells.",
     "High", 4, "Data Analyst", "Done"),

    ("W2-05",
     "Define RL environment & state-action space",
     "Formally define: State S = {region}, Action A = {AWS, Azure, GCP}, "
     "Reward R = (1-C_norm)·Wc + (1-L_norm)·Wl + A·Wa. "
     "Document in a design spec.",
     "Critical", 5, "RL Engineer", "Done"),

    ("W2-06",
     "Implement Q-Learning agent (tabular)",
     "Code QAgent class with Q-table initialisation, "
     "epsilon-greedy action selection, Q-value update rule, "
     "and hyperparameter config (α=0.1, γ=0.9, ε-decay=0.997).",
     "Critical", 6, "RL Engineer", "Done"),

    ("W2-07",
     "Build CloudEnvironment simulation class",
     "Implement CloudEnvironment that returns observations from the dataset, "
     "computes reward, tracks episode metrics, and supports reset(). "
     "Integrate structural drift every 500 steps.",
     "High", 5, "RL Engineer", "Done"),

    ("W2-08",
     "Initial training run & sanity check (500 episodes)",
     "Train agent for 500 episodes, plot raw reward curve per episode, "
     "verify Q-table values are updating, confirm epsilon decay. "
     "Log key metrics to CSV.",
     "High", 3, "RL Engineer", "Done"),

    ("W2-09",
     "Implement rule-based baseline heuristic",
     "Code greedy rule-based selector for fair comparison. "
     "Use weighted scoring identical to reward function weights. "
     "Record baseline performance per region.",
     "Medium", 3, "RL Engineer", "Done"),

    ("W2-10",
     "Unit tests for environment and agent",
     "Write pytest unit tests: reward function correctness, "
     "Q-table shape, action selection coverage, env reset integrity. "
     "Achieve ≥80% code coverage.",
     "Medium", 3, "QA", "In Progress"),
]

bg_toggle = [WHITE, BLUE_LIGHT]
status_colors = {
    "Done": "C6EFCE",
    "In Progress": YELLOW,
    "To Do": "FCE4D6",
}

for ri, row_data in enumerate(backlog, 4):
    bg = bg_toggle[(ri - 4) % 2]
    for ci, val in enumerate(row_data, 1):
        cell_bg = bg
        if ci == 7:  # Status column
            cell_bg = status_colors.get(val, bg)
        cell_style(ws_plan, ri, ci, val,
                   bg=cell_bg,
                   halign="left" if ci == 3 else "center",
                   bold=(ci == 4 and val == "Critical"))
    ws_plan.row_dimensions[ri].height = 52

# ---------- Column Widths ----------
col_widths = [10, 32, 55, 12, 22, 18, 16]
for ci, w in enumerate(col_widths, 1):
    ws_plan.column_dimensions[get_column_letter(ci)].width = w

# ──────────────────────────────────────────────
# Sheet 2: Sprint Execution Log – Week 2
# ──────────────────────────────────────────────
ws_exec = wb.create_sheet("Sprint Execution Week 2")

ws_exec.merge_cells("A1:F1")
e_title = ws_exec["A1"]
e_title.value = "SPRINT EXECUTION LOG – WEEK 2"
e_title.font = Font(bold=True, size=16, color=WHITE, name="Calibri")
e_title.fill = PatternFill("solid", fgColor=BLUE_DARK)
e_title.alignment = Alignment(horizontal="center", vertical="center")
e_title.border = medium_border
ws_exec.row_dimensions[1].height = 36

exec_headers = ["Day", "Task Worked On", "Activity Description",
                "Output / Deliverable", "Blocker (if any)", "Hours"]
for ci, h in enumerate(exec_headers, 1):
    c = ws_exec.cell(row=2, column=ci, value=h)
    c.font = Font(bold=True, size=11, color=WHITE, name="Calibri")
    c.fill = PatternFill("solid", fgColor=BLUE_MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = full_border
ws_exec.row_dimensions[2].height = 26

exec_log = [
    ("Day 1", "W2-01 / W2-02",
     "Surveyed public datasets: Azure Monitor, GCP BigQuery public tables, "
     "Kaggle cloud pricing. Evaluated 6 candidate datasets. "
     "Decision: hybrid approach – augment synthetic baseline with "
     "public GCP/AWS pricing data for realism.",
     "Dataset evaluation report (markdown); 1 candidate CSV downloaded",
     "GCP dataset required sign-up approval", 6),

    ("Day 2", "W2-03",
     "Built preprocessing pipeline in Pandas. Handled 43 missing rows "
     "(imputed median for latency; dropped cost nulls). "
     "Applied Min-Max normalisation across cost & latency columns. "
     "One-hot encoded provider and region fields.",
     "cloud_performance_data_clean.csv (980 records, 12 features)",
     "None", 5),

    ("Day 3", "W2-04",
     "Performed EDA: matplotlib/seaborn distribution plots, "
     "Pearson correlation heatmap, provider-vs-region box plots. "
     "Key finding: AWS has lowest median latency in US/EU; "
     "GCP cheapest in APAC; Azure most available globally.",
     "EDA Jupyter notebook section (cells 1–15 with markdown commentary)",
     "None", 4),

    ("Day 4", "W2-05 / W2-06",
     "Formalised RL environment spec (state, action, reward, terminal). "
     "Implemented QAgent class: Q-table (5×3), ε-greedy policy, "
     "Q-update rule, hyperparameter config dict.",
     "q_agent.py (QAgent class, 120 LOC); environment_spec.md",
     "Reward scale sensitivity required tuning – "
     "availability values (0.95–0.9999) too narrow, rescaled to [0,1].",
     6),

    ("Day 5", "W2-07",
     "Built CloudEnvironment class: loads cleaned CSV, "
     "samples random region per step, computes weighted reward, "
     "implements structural drift (performance degradation every 500 eps).",
     "cloud_env.py (CloudEnvironment class, 180 LOC); reset() verified",
     "Drift schedule required careful episode indexing", 5),

    ("Day 6", "W2-08 / W2-09",
     "Ran initial 500-episode training; plotted per-episode reward curve. "
     "Q-table values converging after ~150 episodes. "
     "Coded greedy rule-based baseline with same weights. "
     "RL already outperforming baseline by ep ~300.",
     "training_sanity_check.png; baseline_results.csv; "
     "episode_metrics_500.csv",
     "None", 6),

    ("Day 7", "W2-10 + Review",
     "Wrote pytest unit tests for reward function, Q-table shape, "
     "ε-decay schedule, env.reset() integrity. "
     "Ran code coverage; achieved 82%. "
     "Team review of all Week 2 deliverables.",
     "test_agent.py; test_env.py; coverage report (82%); "
     "peer review notes",
     "One edge case in drift logic needed a fix", 5),
]

bg_t = [WHITE, BLUE_LIGHT]
for ri, row_d in enumerate(exec_log, 3):
    bg = bg_t[(ri - 3) % 2]
    for ci, val in enumerate(row_d, 1):
        cell_style(ws_exec, ri, ci, val,
                   bg=bg,
                   halign="left" if ci in (2, 3, 4, 5) else "center",
                   bold=(ci == 1))
    ws_exec.row_dimensions[ri].height = 60

exec_col_widths = [10, 20, 55, 42, 35, 10]
for ci, w in enumerate(exec_col_widths, 1):
    ws_exec.column_dimensions[get_column_letter(ci)].width = w

# ──────────────────────────────────────────────
# Sheet 3: Sprint Retrospective – Week 2
# ──────────────────────────────────────────────
ws_retro = wb.create_sheet("Sprint Retrospective Week 2")

# Title
ws_retro.merge_cells("A1:D1")
r_title = ws_retro["A1"]
r_title.value = "Sprint Retrospective"
r_title.font = Font(bold=True, size=14, color=WHITE, name="Calibri")
r_title.fill = PatternFill("solid", fgColor=BLUE_MID)
r_title.alignment = Alignment(horizontal="center", vertical="center")
r_title.border = medium_border
ws_retro.row_dimensions[1].height = 32

# Column headers
retro_cols = [
    ("What went well", "E2EFDA"),
    ("What went poorly", "FCE4D6"),
    ("What ideas do you have", "FFF2CC"),
    ("How should we take action", "DAE3F3"),
]
col_header_fonts = ["375623", "9C0006", "7F6000", "1F3864"]

for ci, (hdr, bg) in enumerate(retro_cols, 1):
    c = ws_retro.cell(row=2, column=ci, value=hdr)
    c.font = Font(bold=True, size=11, color=col_header_fonts[ci-1], name="Calibri")
    c.fill = PatternFill("solid", fgColor=bg)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = full_border
ws_retro.row_dimensions[2].height = 28

# Description row (italic, matches week 1 style)
descriptions = [
    ("This section highlights the successes and positive outcomes from the sprint. "
     "It helps the team recognise achievements and identify practices that should be continued.",
     "E2EFDA", "375623"),
    ("This section identifies the challenges, roadblocks, or failures encountered "
     "during the sprint. It helps pinpoint areas that need improvement or change.",
     "FCE4D6", "9C0006"),
    ("This section is for brainstorming new approaches, tools, or strategies to enhance "
     "the team's efficiency, productivity, or project outcomes.",
     "FFF2CC", "7F6000"),
    ("This section outlines specific steps or solutions to address the issues and implement "
     "the ideas discussed, ensuring continuous improvement in future sprints.",
     "DAE3F3", "1F3864"),
]
for ci, (txt, bg, fc) in enumerate(descriptions, 1):
    c = ws_retro.cell(row=3, column=ci, value=txt)
    c.font = Font(italic=True, size=10, color=fc, name="Calibri")
    c.fill = PatternFill("solid", fgColor=bg)
    c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    c.border = full_border
ws_retro.row_dimensions[3].height = 60

# Retrospective data rows
retro_rows = [
    (
        "Successfully sourced and evaluated multiple real-world and synthetic cloud datasets.",
        "Initial difficulty in obtaining fully labelled real-time cloud performance data from providers.",
        "Combine real public pricing data with synthetic latency/availability for a richer dataset.",
        "Integrate AWS Cost Explorer and GCP Billing Export APIs in Week 3 for live data enrichment.",
    ),
    (
        "Built and validated a clean preprocessing pipeline with Min-Max normalisation.",
        "Reward function sensitivity to narrow availability range (0.95–0.9999) caused slow Q-value divergence.",
        "Rescale availability to a wider [0, 1] range using a sigmoid or linear stretch transformation.",
        "Update CloudEnvironment.compute_reward() with rescaled availability values before Week 3 training.",
    ),
    (
        "Q-Learning agent implemented and Q-table convergence verified within 150 episodes.",
        "Unit test coverage reached only 82% – drift logic edge cases were missed initially.",
        "Add property-based tests (Hypothesis library) for the structural drift and reward functions.",
        "Write 5 additional parameterised pytest cases targeting drift schedule and reward boundary conditions.",
    ),
    (
        "Structural drift mechanism coded and integrated into CloudEnvironment – functional end-to-end.",
        "Team coordination overhead during Day 4 (environment spec vs. agent implementation misalignment).",
        "Hold a 15-minute daily stand-up to sync environment spec changes before coding begins.",
        "Formalise a shared config.py constants file so all team members reference identical hyperparameters.",
    ),
    (
        "Rule-based baseline implemented; early RL superiority observed by episode 300.",
        "EDA was time-intensive due to manual plot customisation.",
        "Use a predefined seaborn theme and figure template to speed up future EDA sessions.",
        "Create a reusable plot_utils.py module with standard chart functions for all subsequent weeks.",
    ),
    (
        "Comprehensive EDA completed; key provider strengths per region identified and documented.",
        "Dataset schema finalisation took longer than expected; delayed start of agent coding by half a day.",
        "Define and freeze the dataset schema at the start of sprint planning to avoid mid-sprint changes.",
        "Add 'Schema Sign-off' as a mandatory Day-1 checklist item in all future sprint planning sheets.",
    ),
]

bg_pairs = [
    ("E2EFDA", "FCE4D6", "FFF2CC", "DAE3F3"),
    (WHITE,    WHITE,    WHITE,    WHITE),
]
for ri, retro_row in enumerate(retro_rows, 4):
    bg_set = bg_pairs[ri % 2]
    for ci, (val, bg) in enumerate(zip(retro_row, bg_set), 1):
        c = ws_retro.cell(row=ri, column=ci, value=val)
        c.font = Font(size=10, name="Calibri")
        c.fill = PatternFill("solid", fgColor=bg)
        c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        c.border = full_border
    ws_retro.row_dimensions[ri].height = 52

retro_col_widths = [48, 48, 48, 48]
for ci, w in enumerate(retro_col_widths, 1):
    ws_retro.column_dimensions[get_column_letter(ci)].width = w

# ──────────────────────────────────────────────
# Sheet 4: Dataset & Model Summary
# ──────────────────────────────────────────────
ws_ds = wb.create_sheet("Dataset & Model Summary")

ws_ds.merge_cells("A1:E1")
ds_title = ws_ds["A1"]
ds_title.value = "WEEK 2 – DATASET & MODEL READINESS SUMMARY"
ds_title.font = Font(bold=True, size=15, color=WHITE, name="Calibri")
ds_title.fill = PatternFill("solid", fgColor=BLUE_DARK)
ds_title.alignment = Alignment(horizontal="center", vertical="center")
ds_title.border = medium_border
ws_ds.row_dimensions[1].height = 34

# ---- Dataset Details ----
ws_ds.merge_cells("A2:E2")
ds_sec = ws_ds["A2"]
ds_sec.value = "SECTION A – DATASET DETAILS"
ds_sec.font = Font(bold=True, size=12, color=WHITE, name="Calibri")
ds_sec.fill = PatternFill("solid", fgColor=BLUE_MID)
ds_sec.alignment = Alignment(horizontal="center", vertical="center")
ds_sec.border = full_border
ws_ds.row_dimensions[2].height = 22

ds_table_headers = ["Attribute", "Value / Description",
                    "Source / Tool", "Format", "Status"]
for ci, h in enumerate(ds_table_headers, 1):
    c = ws_ds.cell(row=3, column=ci, value=h)
    c.font = Font(bold=True, size=10, color=WHITE, name="Calibri")
    c.fill = PatternFill("solid", fgColor="4472C4")
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = full_border
ws_ds.row_dimensions[3].height = 22

ds_info = [
    ("Primary Dataset", "Synthetic cloud performance data augmented with public pricing",
     "Generated via NumPy/Pandas; GCP pricing CSV", "CSV", "✅ Ready"),
    ("Records", "1,000 rows (post-cleaning: 980 valid records)",
     "Data preprocessing pipeline", "Tabular", "✅ Complete"),
    ("Features", "12 features: provider, region, cost_usd, latency_ms, availability, "
     "cost_norm, latency_norm, avail_rescaled, timestamp, workload_type, bandwidth_mbps, error_rate",
     "Feature engineering step", "Float/String", "✅ Complete"),
    ("Cloud Providers", "AWS, Azure, GCP (3 providers)", "Public pricing docs", "Categorical", "✅ Complete"),
    ("Regions", "US-East, EU-West, APAC, US-West, South-America (5 regions)",
     "GCP/AWS region list", "Categorical", "✅ Complete"),
    ("Normalisation", "Min-Max scaling: cost ∈ [0,1], latency ∈ [0,1], availability rescaled to [0,1]",
     "sklearn MinMaxScaler", "Float", "✅ Applied"),
    ("Train/Test Split", "80/20 split for offline evaluation; Online RL uses full dataset",
     "sklearn train_test_split", "N/A", "✅ Done"),
    ("Missing Values", "43 rows with missing latency filled with median; 0 cost-null rows retained",
     "Pandas fillna / dropna", "N/A", "✅ Handled"),
    ("Data File", "cloud_performance_data.csv  →  cloud_performance_data_clean.csv",
     "Project root directory", "CSV", "✅ Saved"),
]

for ri, row_d in enumerate(ds_info, 4):
    bg = BLUE_LIGHT if ri % 2 == 0 else WHITE
    for ci, val in enumerate(row_d, 1):
        c = ws_ds.cell(row=ri, column=ci, value=val)
        c.font = Font(size=10, name="Calibri",
                      color="375623" if val.startswith("✅") else "000000")
        c.fill = PatternFill("solid", fgColor=bg)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c.border = full_border
    ws_ds.row_dimensions[ri].height = 40

# ---- Model Details ----
model_start = 4 + len(ds_info) + 1
ws_ds.merge_cells(f"A{model_start}:E{model_start}")
ms = ws_ds[f"A{model_start}"]
ms.value = "SECTION B – RL MODEL CONFIGURATION"
ms.font = Font(bold=True, size=12, color=WHITE, name="Calibri")
ms.fill = PatternFill("solid", fgColor=BLUE_MID)
ms.alignment = Alignment(horizontal="center", vertical="center")
ms.border = full_border
ws_ds.row_dimensions[model_start] = ws_ds.row_dimensions[model_start]

model_headers = ["Parameter", "Value", "Rationale", "File", "Status"]
for ci, h in enumerate(model_headers, 1):
    c = ws_ds.cell(row=model_start + 1, column=ci, value=h)
    c.font = Font(bold=True, size=10, color=WHITE, name="Calibri")
    c.fill = PatternFill("solid", fgColor="4472C4")
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = full_border
ws_ds.row_dimensions[model_start + 1].height = 22

model_params = [
    ("Algorithm", "Tabular Q-Learning",
     "State & action spaces are small (5×3); no need for neural networks",
     "q_agent.py", "✅ Implemented"),
    ("State Space (S)", "5 regions (US-East, EU-West, APAC, US-West, South-America)",
     "Each region has distinct provider performance characteristics",
     "cloud_env.py", "✅ Defined"),
    ("Action Space (A)", "3 actions: {0=AWS, 1=Azure, 2=GCP}",
     "Three major cloud providers in scope",
     "q_agent.py", "✅ Defined"),
    ("Reward Function", "R = (1−C_norm)·Wc + (1−L_norm)·Wl + A_rescaled·Wa",
     "Inverted cost & latency (minimise); direct availability (maximise)",
     "cloud_env.py", "✅ Implemented"),
    ("Learning Rate (α)", "0.1",
     "Moderate update speed; prevents oscillation",
     "config.py", "✅ Set"),
    ("Discount Factor (γ)", "0.9",
     "Slightly discounts future; appropriate for episodic tasks",
     "config.py", "✅ Set"),
    ("Epsilon Start (ε₀)", "1.0 (100% exploration)",
     "Full exploration at start for unbiased Q-value initialisation",
     "q_agent.py", "✅ Set"),
    ("Epsilon Decay", "0.997 per episode",
     "Gradual shift from exploration to exploitation over ~1,000 episodes",
     "q_agent.py", "✅ Set"),
    ("Epsilon Min (ε_min)", "0.02",
     "Always retain 2% exploration to handle drift",
     "q_agent.py", "✅ Set"),
    ("Structural Drift", "Every 500 episodes – top provider's cost ×1.5, latency ×1.3",
     "Simulates real-world provider performance shifts",
     "cloud_env.py", "✅ Integrated"),
    ("Initial Training", "500-episode sanity check run",
     "Validates convergence & Q-table update correctness before full run",
     "train_sanity.py", "✅ Completed"),
    ("Full Training Target", "5,000 episodes × 4 weight scenarios = 20,000 runs (Week 3)",
     "Sufficient for convergence across all scenarios",
     "run_simulation_dynamic.py", "⏳ Week 3"),
]

for ri, row_d in enumerate(model_params, model_start + 2):
    bg = BLUE_LIGHT if ri % 2 == 0 else WHITE
    for ci, val in enumerate(row_d, 1):
        c = ws_ds.cell(row=ri, column=ci, value=val)
        c.font = Font(size=10, name="Calibri",
                      color="375623" if "✅" in str(val) else
                      ("FF6600" if "⏳" in str(val) else "000000"))
        c.fill = PatternFill("solid", fgColor=bg)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c.border = full_border
    ws_ds.row_dimensions[ri].height = 38

ds_col_widths = [28, 48, 50, 28, 18]
for ci, w in enumerate(ds_col_widths, 1):
    ws_ds.column_dimensions[get_column_letter(ci)].width = w

# ──────────────────────────────────────────────
# Save
# ──────────────────────────────────────────────
out_path = r"e:\Users\Lenovo\Desktop\Major Project\First Review\Sprint Retro week 2.xlsx"
wb.save(out_path)
print(f"✅  Saved: {out_path}")
