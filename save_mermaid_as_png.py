from PIL import Image, ImageDraw, ImageFont
import textwrap

heuristic = '''flowchart TB
A[Cloud Metrics\n(Cost, Latency, Availability)] --> B[Rule-Based / Heuristic Logic\n(Min Cost / Min Latency)]
B --> C[Cloud Provider Selection]
C --> D[Selected Provider]
D --> E[No Learning / Static Policy]
style A fill:#e3f2fd,stroke:#333,stroke-width:1px
style B fill:#90caf9,stroke:#333,stroke-width:1px
style C fill:#bbdefb,stroke:#333,stroke-width:1px
style D fill:#e8eaf6,stroke:#333,stroke-width:1px
style E fill:#ffcdd2,stroke:#333,stroke-width:1px
'''

rl = '''flowchart TB
A[Cloud Metrics\n(Cost, Latency, Availability, Region)] --> B[State Representation & Preprocessing\n(Normalization, Encoding)]
B --> C[Reinforcement Learning Agent\n(Q-Learning)]
C --> D[Cloud Provider Recommendation]
D --> E[Selected Provider]
E --> F[Performance Feedback\n(Reward Calculation)]
F --> C
subgraph Legend
  L1[ε-greedy exploration]:::note
  L2[Structural Drift events]:::warn
end
classDef note fill:#fff9c4,stroke:#333
classDef warn fill:#ffccbc,stroke:#333
style A fill:#e3f2fd,stroke:#333,stroke-width:1px
style B fill:#81d4fa,stroke:#333,stroke-width:1px
style C fill:#4dd0e1,stroke:#333,stroke-width:1px
style D fill:#b2ebf2,stroke:#333,stroke-width:1px
style F fill:#c8e6c9,stroke:#333,stroke-width:1px
'''

DIAGRAMS = {
    'heuristic_architecture.png': heuristic,
    'rl_architecture.png': rl,
}

font = ImageFont.load_default()
max_width = 1400
margin = 16
line_spacing = 6

for filename, text in DIAGRAMS.items():
    # Wrap long lines to fit within max_width using the default font
    wrapped_lines = []
    for raw_line in text.splitlines():
        wrapped_lines.extend(textwrap.wrap(raw_line, width=120) or [''])

    # estimate height using a temporary draw (cross-platform font metrics)
    temp_img = Image.new('RGB', (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)
    try:
        bbox = temp_draw.textbbox((0, 0), 'A', font=font)
        line_height = (bbox[3] - bbox[1]) + line_spacing
    except Exception:
        try:
            bbox = font.getbbox('A')
            line_height = (bbox[3] - bbox[1]) + line_spacing
        except Exception:
            line_height = 14 + line_spacing
    img_height = margin * 2 + line_height * len(wrapped_lines)

    img = Image.new('RGB', (max_width, img_height), color='white')
    draw = ImageDraw.Draw(img)

    y = margin
    for line in wrapped_lines:
        draw.text((margin, y), line, fill='black', font=font)
        y += line_height

    img.save(filename)
    print(f'Saved {filename}')
