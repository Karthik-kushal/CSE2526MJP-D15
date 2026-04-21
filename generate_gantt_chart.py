import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime, timedelta
import numpy as np

# Create figure and axis
fig, ax = plt.subplots(figsize=(16, 10))

# Define tasks with start dates (weeks from Jan 6, 2026) and durations (weeks)
tasks = [
    # Planning & Requirements
    ('Project Kickoff & Stakeholder Analysis', 0, 1, 'Planning'),
    ('Requirements Analysis (RSD)', 1, 2, 'Planning'),
    ('Requirements Review & Approval', 3, 1, 'Planning'),
    
    # Design Phase
    ('System Architecture Design (SDD)', 4, 2, 'Design'),
    ('Database Schema Design', 6, 1, 'Design'),
    ('API Specification & Documentation', 7, 1, 'Design'),
    ('Design Review & Security Assessment', 8, 1, 'Design'),
    
    # Backend Implementation
    ('Access Control Module (JWT, PBKDF2, RBAC)', 9, 2, 'Backend'),
    ('Secure Storage Module (AES-128)', 11, 2, 'Backend'),
    ('Watermarking Module (DWT, SHA-256)', 13, 2, 'Backend'),
    ('Main FastAPI Server (32 Endpoints)', 15, 2, 'Backend'),
    ('Reporting Module (PDF Generation)', 17, 1, 'Backend'),
    
    # Frontend Implementation
    ('React Component Architecture', 9, 2, 'Frontend'),
    ('Authentication UI (Login/Register)', 11, 1, 'Frontend'),
    ('Image Upload & Dashboard UI', 13, 1, 'Frontend'),
    ('Diagnosis Visualization & Reports', 15, 1, 'Frontend'),
    ('Role-Based Navigation & Styling', 17, 2, 'Frontend'),
    
    # AI Model Implementation
    ('Model Training & Validation (EfficientNetB0)', 9, 3, 'AI Model'),
    ('Model Optimization (Inference Speed)', 12, 1, 'AI Model'),
    ('Model Integration with FastAPI', 15, 1, 'AI Model'),
    ('Accuracy Testing & Benchmarking', 17, 1, 'AI Model'),
    
    # Testing Phase
    ('Unit Testing (pytest, 90+ tests)', 20, 2, 'Testing'),
    ('Integration Testing (Module Interactions)', 22, 2, 'Testing'),
    ('System Testing (End-to-End Workflows)', 24, 2, 'Testing'),
    ('Performance & Load Testing (JMeter)', 26, 1, 'Testing'),
    ('Security Testing & Penetration Testing', 27, 1, 'Testing'),
    ('User Acceptance Testing (UAT)', 28, 1, 'Testing'),
    
    # Documentation & Deployment
    ('Complete Technical Documentation', 19, 2, 'Documentation'),
    ('Deployment Plan & Runbooks', 21, 1, 'Documentation'),
    ('User Training Materials', 23, 1, 'Documentation'),
    ('Production Deployment (Blue-Green)', 30, 1, 'Deployment'),
    ('Post-Deployment Validation', 31, 1, 'Deployment'),
    
    # Post-Deployment
    ('24/7 Monitoring & Support', 32, 4, 'Maintenance'),
    ('Bug Fixes & Performance Tuning', 32, 4, 'Maintenance'),
    ('Continuous Model Monitoring', 32, 4, 'Maintenance'),
    ('Healthcare Compliance Audit', 36, 2, 'Audit'),
]

# Define colors for each phase
colors = {
    'Planning': '#FF6B6B',
    'Design': '#4ECDC4',
    'Backend': '#45B7D1',
    'Frontend': '#96CEB4',
    'AI Model': '#FFEAA7',
    'Testing': '#DDA15E',
    'Documentation': '#BC6C25',
    'Deployment': '#8B0000',
    'Maintenance': '#6C757D',
    'Audit': '#9B59B6',
}

# Plot bars
y_pos = np.arange(len(tasks))
for i, (task_name, start, duration, phase) in enumerate(tasks):
    ax.barh(i, duration, left=start, height=0.6, 
            color=colors[phase], edgecolor='black', linewidth=0.5)
    
    # Add duration text on bars
    if duration > 0.5:
        ax.text(start + duration/2, i, f'{int(duration)}w', 
               ha='center', va='center', fontsize=7, fontweight='bold')

# Formatting
ax.set_yticks(y_pos)
ax.set_yticklabels([task[0] for task in tasks], fontsize=9)
ax.set_xlabel('Weeks', fontsize=11, fontweight='bold')
ax.set_title('Secure Medical Image Diagnosis System - Project Gantt Chart\n24-Week Timeline (Jan 6 - Aug 25, 2026)', 
            fontsize=14, fontweight='bold', pad=20)

# Set x-axis limits (0 to 38 weeks)
ax.set_xlim(0, 38)
ax.set_xticks(range(0, 39, 2))
ax.set_xticklabels([f'W{i}' for i in range(0, 39, 2)], fontsize=9)

# Add grid
ax.grid(True, axis='x', alpha=0.3, linestyle='--')

# Create legend
legend_elements = [mpatches.Patch(facecolor=colors[phase], edgecolor='black', label=phase) 
                  for phase in ['Planning', 'Design', 'Backend', 'Frontend', 'AI Model', 
                               'Testing', 'Documentation', 'Deployment', 'Maintenance', 'Audit']]
ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1.02, 1), 
         fontsize=10, title='Project Phases', title_fontsize=11)

# Adjust layout
plt.tight_layout()

# Save as JPEG
output_path = r'c:\Users\TANU\OneDrive\Desktop\Majorcode\SMIDS_Gantt_Chart.jpeg'
plt.savefig(output_path, format='jpeg', dpi=300, bbox_inches='tight')
print(f"Gantt chart saved successfully to: {output_path}")

# Also save as PNG for backup
png_path = r'c:\Users\TANU\OneDrive\Desktop\Majorcode\SMIDS_Gantt_Chart.png'
plt.savefig(png_path, format='png', dpi=300, bbox_inches='tight')
print(f"Gantt chart also saved as PNG to: {png_path}")

plt.close()
