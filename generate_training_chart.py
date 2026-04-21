#!/usr/bin/env python3
"""
Training Comparison Chart Generator (First Row Only)
Visualizes the v4 Production model training phases with key metrics
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# Set style
plt.style.use('seaborn-v0_8-darkgrid')

# Create single-row training comparison
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Pneumonia Detection Model - Training Comparison (v4 Production)', 
             fontsize=18, fontweight='bold', y=1.00)

# ============================================================================
# 1. Training Phase Comparison (Left)
# ============================================================================
ax1 = axes[0]
phases = ['Phase 1\n(Frozen)', 'Phase 2\n(Fine-tune)']
val_auc = [0.7683, 0.9193]
colors_phase = ['#FF006E', '#00D9FF']
bars1 = ax1.bar(phases, val_auc, color=colors_phase, alpha=0.85, edgecolor='black', linewidth=2.5, width=0.6)
ax1.set_ylabel('Validation AUC', fontweight='bold', fontsize=12)
ax1.set_ylim([0, 1.0])
ax1.set_title('Best Validation AUC by Phase', fontweight='bold', fontsize=13, pad=15)
for i, (bar, val) in enumerate(zip(bars1, val_auc)):
    ax1.text(bar.get_x() + bar.get_width()/2, val + 0.03, f'{val:.4f}', 
             ha='center', va='bottom', fontweight='bold', fontsize=12)
ax1.grid(axis='y', alpha=0.3)
ax1.set_axisbelow(True)

# ============================================================================
# 2. Training Accuracy Comparison (Center)
# ============================================================================
ax2 = axes[1]
metrics = ['Train', 'Val']
phase1_acc = [0.4957, 0.2699]
phase2_acc = [0.9363, 0.7597]
x = np.arange(len(metrics))
width = 0.35
bars2a = ax2.bar(x - width/2, phase1_acc, width, label='Phase 1 (Frozen)', 
                  color='#FF006E', alpha=0.85, edgecolor='black', linewidth=2)
bars2b = ax2.bar(x + width/2, phase2_acc, width, label='Phase 2 (Fine-tune)', 
                  color='#00D9FF', alpha=0.85, edgecolor='black', linewidth=2)
ax2.set_ylabel('Accuracy', fontweight='bold', fontsize=12)
ax2.set_ylim([0, 1.0])
ax2.set_title('Training vs Validation Accuracy', fontweight='bold', fontsize=13, pad=15)
ax2.set_xticks(x)
ax2.set_xticklabels(metrics, fontsize=11)
ax2.legend(loc='upper left', fontsize=10, framealpha=0.9)
ax2.grid(axis='y', alpha=0.3)
ax2.set_axisbelow(True)

# Add value labels
for bars in [bars2a, bars2b]:
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.025,
                f'{height:.1%}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# ============================================================================
# 3. Learning Rate Schedule (Right)
# ============================================================================
ax3 = axes[2]
phases_lr = ['Phase 1\n(Frozen)', 'Phase 2\n(Fine-tune)']
lr_values = [0.0001, 0.00005]
bars3 = ax3.bar(phases_lr, lr_values, color=['#FF006E', '#00D9FF'], 
                alpha=0.85, edgecolor='black', linewidth=2.5, width=0.6)
ax3.set_ylabel('Learning Rate', fontweight='bold', fontsize=12)
ax3.set_yscale('log')
ax3.set_title('Learning Rate by Phase', fontweight='bold', fontsize=13, pad=15)
ax3.grid(axis='y', alpha=0.3, which='both')
ax3.set_axisbelow(True)
for bar, val in zip(bars3, lr_values):
    ax3.text(bar.get_x() + bar.get_width()/2, val * 2, f'{val:.5f}', 
             ha='center', va='bottom', fontweight='bold', fontsize=11)

plt.tight_layout()

# Save the figure
output_path = 'model/training_comparison_chart.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✓ Training comparison chart saved to: {output_path}")

# Display
plt.show()
