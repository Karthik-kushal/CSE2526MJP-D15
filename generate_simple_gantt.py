import matplotlib.pyplot as plt
import numpy as np

# Create figure and axis
fig, ax = plt.subplots(figsize=(12, 7))

# Define tasks with their duration (weeks)
tasks = [
    'Requirements Analysis (RSD)',
    'System Design (SDD)',
    'Access Control Module',
    'Secure Storage Module',
    'Watermarking Module',
    'FastAPI Backend Server',
    'Frontend React UI',
    'AI Model Integration',
    'Testing & Validation',
    'Deployment & Documentation'
]

durations = [4, 4, 3, 3, 3, 4, 4, 3, 5, 2]

# Create colors
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#45B7D1', '#45B7D1', 
          '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA15E', '#8B0000']

# Plot horizontal bars
y_pos = np.arange(len(tasks))
bars = ax.barh(y_pos, durations, color=colors, edgecolor='black', linewidth=1.2)

# Add duration labels on bars
for i, (bar, duration) in enumerate(zip(bars, durations)):
    width = bar.get_width()
    ax.text(width/2, bar.get_y() + bar.get_height()/2, 
            str(duration), 
            ha='center', va='center', fontsize=12, fontweight='bold', color='white')

# Formatting
ax.set_yticks(y_pos)
ax.set_yticklabels(tasks, fontsize=11)
ax.set_xlabel('Duration (Weeks)', fontsize=12, fontweight='bold')
ax.set_title('Secure Medical Image Diagnosis System\nProject Timeline Overview', 
            fontsize=14, fontweight='bold', pad=20)

# Set x-axis limits
ax.set_xlim(0, 9)
ax.set_xticks(range(0, 10))
ax.set_xticklabels([str(i) for i in range(0, 10)], fontsize=11)

# Add grid
ax.grid(True, axis='x', alpha=0.3, linestyle='--')
ax.set_axisbelow(True)

# Invert y-axis so first task is at top
ax.invert_yaxis()

# Adjust layout
plt.tight_layout()

# Save as JPEG
output_path = r'c:\Users\TANU\OneDrive\Desktop\Majorcode\SMIDS_Simple_Gantt.jpeg'
plt.savefig(output_path, format='jpeg', dpi=300, bbox_inches='tight')
print(f"Simple Gantt chart saved to: {output_path}")

plt.close()
