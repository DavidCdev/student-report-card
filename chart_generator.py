"""
Chart Generator Module
Creates subject-wise performance charts using matplotlib
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import os
from typing import List
from student_mark_manager import Student, SubjectMark


class ChartGenerator:
    """Generates subject-wise performance charts for students"""
    
    def __init__(self):
        """Initialize the chart generator"""
        self.color_scheme = {
            'excellent': '#2e7d32',  # Green
            'good': '#1976d2',       # Blue
            'average': '#f57c00',    # Orange
            'poor': '#c62828'        # Red
        }
    
    def _get_color_for_percentage(self, percentage: float) -> str:
        """Get color based on percentage"""
        if percentage >= 80:
            return self.color_scheme['excellent']
        elif percentage >= 60:
            return self.color_scheme['good']
        elif percentage >= 40:
            return self.color_scheme['average']
        else:
            return self.color_scheme['poor']
    
    def _create_bar_chart(self, student: Student, output_path: str):
        """Create a bar chart showing marks for each subject"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        subjects = [s.subject_name for s in student.subjects]
        marks_obtained = [s.marks_obtained for s in student.subjects]
        max_marks = [s.max_marks for s in student.subjects]
        percentages = [s.percentage for s in student.subjects]
        
        x = np.arange(len(subjects))
        width = 0.35
        
        # Create bars
        bars1 = ax.bar(x - width/2, marks_obtained, width, 
                      label='Marks Obtained', 
                      color=[self._get_color_for_percentage(p) for p in percentages])
        bars2 = ax.bar(x + width/2, max_marks, width, 
                      label='Maximum Marks', 
                      color='lightgrey', alpha=0.7)
        
        # Add percentage labels on bars
        for i, (bar, pct) in enumerate(zip(bars1, percentages)):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{pct:.1f}%',
                   ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        # Customize chart
        ax.set_xlabel('Subjects', fontsize=12, fontweight='bold')
        ax.set_ylabel('Marks', fontsize=12, fontweight='bold')
        ax.set_title(f'Subject-wise Performance - {student.name}', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(subjects, rotation=45, ha='right')
        ax.legend(loc='upper right')
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_pie_chart(self, student: Student, output_path: str):
        """Create a pie chart showing grade distribution"""
        # Count grades
        grade_counts = {}
        for subject in student.subjects:
            grade = subject.grade
            grade_counts[grade] = grade_counts.get(grade, 0) + 1
        
        if not grade_counts:
            return
        
        grades = list(grade_counts.keys())
        counts = list(grade_counts.values())
        
        # Color mapping for grades
        grade_colors = {
            'A+': '#2e7d32',
            'A': '#4caf50',
            'B+': '#8bc34a',
            'B': '#cddc39',
            'C+': '#ffc107',
            'C': '#ff9800',
            'F': '#f44336'
        }
        
        colors_list = [grade_colors.get(grade, '#9e9e9e') for grade in grades]
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        wedges, texts, autotexts = ax.pie(counts, labels=grades, colors=colors_list,
                                          autopct='%1.1f%%', startangle=90,
                                          textprops={'fontsize': 12, 'fontweight': 'bold'})
        
        # Customize percentage text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(11)
        
        ax.set_title(f'Grade Distribution - {student.name}', 
                    fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_percentage_line_chart(self, student: Student, output_path: str):
        """Create a line chart showing percentage trend across subjects"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        subjects = [s.subject_name for s in student.subjects]
        percentages = [s.percentage for s in student.subjects]
        
        # Create line plot
        line = ax.plot(subjects, percentages, marker='o', linewidth=2.5, 
                      markersize=10, color='#1976d2', markerfacecolor='#1976d2',
                      markeredgecolor='white', markeredgewidth=2)
        
        # Add percentage labels
        for i, (subj, pct) in enumerate(zip(subjects, percentages)):
            ax.annotate(f'{pct:.1f}%', 
                       (i, pct), 
                       textcoords="offset points", 
                       xytext=(0,10), 
                       ha='center',
                       fontsize=9,
                       fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
        
        # Add grade threshold lines
        ax.axhline(y=90, color='green', linestyle='--', alpha=0.5, label='A+ Threshold')
        ax.axhline(y=80, color='blue', linestyle='--', alpha=0.5, label='A Threshold')
        ax.axhline(y=60, color='orange', linestyle='--', alpha=0.5, label='B Threshold')
        ax.axhline(y=40, color='red', linestyle='--', alpha=0.5, label='C Threshold')
        
        # Customize chart
        ax.set_xlabel('Subjects', fontsize=12, fontweight='bold')
        ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold')
        ax.set_title(f'Percentage Trend Across Subjects - {student.name}', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xticklabels(subjects, rotation=45, ha='right')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_ylim([0, 100])
        ax.legend(loc='best')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_comparison_chart(self, student: Student, output_path: str):
        """Create a comparison chart showing obtained vs maximum marks"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        subjects = [s.subject_name for s in student.subjects]
        marks_obtained = [s.marks_obtained for s in student.subjects]
        max_marks = [s.max_marks for s in student.subjects]
        
        x = np.arange(len(subjects))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, marks_obtained, width, 
                      label='Marks Obtained', 
                      color='#1976d2',
                      edgecolor='navy',
                      linewidth=1.5)
        bars2 = ax.bar(x + width/2, max_marks, width, 
                      label='Maximum Marks', 
                      color='lightgrey',
                      edgecolor='grey',
                      linewidth=1.5,
                      alpha=0.7)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=8)
        
        ax.set_xlabel('Subjects', fontsize=12, fontweight='bold')
        ax.set_ylabel('Marks', fontsize=12, fontweight='bold')
        ax.set_title(f'Marks Comparison - {student.name}', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(subjects, rotation=45, ha='right')
        ax.legend(loc='upper right')
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    def generate_student_charts(self, student: Student, output_dir: str) -> List[str]:
        """
        Generate all charts for a student
        
        Args:
            student: Student object
            output_dir: Directory to save charts
            
        Returns:
            List of paths to generated chart files
        """
        os.makedirs(output_dir, exist_ok=True)
        
        chart_paths = []
        
        # Generate bar chart
        bar_chart_path = os.path.join(output_dir, f"{student.student_id}_bar_chart.png")
        self._create_bar_chart(student, bar_chart_path)
        chart_paths.append(bar_chart_path)
        
        # Generate pie chart
        pie_chart_path = os.path.join(output_dir, f"{student.student_id}_pie_chart.png")
        self._create_pie_chart(student, pie_chart_path)
        chart_paths.append(pie_chart_path)
        
        # Generate line chart
        line_chart_path = os.path.join(output_dir, f"{student.student_id}_line_chart.png")
        self._create_percentage_line_chart(student, line_chart_path)
        chart_paths.append(line_chart_path)
        
        # Generate comparison chart
        comparison_chart_path = os.path.join(output_dir, f"{student.student_id}_comparison_chart.png")
        self._create_comparison_chart(student, comparison_chart_path)
        chart_paths.append(comparison_chart_path)
        
        # Generate combined PDF with all charts
        pdf_path = os.path.join(output_dir, f"{student.student_id}_all_charts.pdf")
        with PdfPages(pdf_path) as pdf:
            for chart_path in chart_paths:
                if os.path.exists(chart_path):
                    img = plt.imread(chart_path)
                    fig = plt.figure(figsize=(11, 8.5))
                    plt.imshow(img)
                    plt.axis('off')
                    pdf.savefig(fig, bbox_inches='tight')
                    plt.close()
        
        chart_paths.append(pdf_path)
        
        return chart_paths

