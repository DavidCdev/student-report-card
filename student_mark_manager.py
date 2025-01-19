"""
Student Mark Management Platform
Main module for managing student marks and generating report cards
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from report_generator import ReportCardGenerator
from chart_generator import ChartGenerator
from policy_manager import PolicyManager


@dataclass
class SubjectMark:
    """Represents marks for a single subject"""
    subject_name: str
    marks_obtained: float
    max_marks: float
    grade: str = ""
    percentage: float = 0.0
    
    def __post_init__(self):
        if self.max_marks > 0:
            self.percentage = (self.marks_obtained / self.max_marks) * 100
            self.grade = self._calculate_grade(self.percentage)
    
    @staticmethod
    def _calculate_grade(percentage: float) -> str:
        """Calculate grade based on percentage"""
        if percentage >= 90:
            return "A+"
        elif percentage >= 80:
            return "A"
        elif percentage >= 70:
            return "B+"
        elif percentage >= 60:
            return "B"
        elif percentage >= 50:
            return "C+"
        elif percentage >= 40:
            return "C"
        else:
            return "F"


@dataclass
class Student:
    """Represents a student with their academic information"""
    student_id: str
    name: str
    class_name: str
    section: str
    roll_number: str
    academic_year: str
    subjects: List[SubjectMark]
    attendance_percentage: float = 0.0
    remarks: str = ""
    
    def calculate_overall_percentage(self) -> float:
        """Calculate overall percentage across all subjects"""
        if not self.subjects:
            return 0.0
        total_obtained = sum(subj.marks_obtained for subj in self.subjects)
        total_max = sum(subj.max_marks for subj in self.subjects)
        return (total_obtained / total_max * 100) if total_max > 0 else 0.0
    
    def get_overall_grade(self) -> str:
        """Get overall grade based on overall percentage"""
        return SubjectMark._calculate_grade(self.calculate_overall_percentage())


class StudentMarkManager:
    """Main class for managing student marks and generating reports"""
    
    def __init__(self, school_name: str = "Academic Excellence School", 
                 school_logo_path: Optional[str] = None):
        """
        Initialize the Student Mark Manager
        
        Args:
            school_name: Name of the school
            school_logo_path: Path to school logo image (optional)
        """
        self.school_name = school_name
        self.school_logo_path = school_logo_path
        self.students: Dict[str, Student] = {}
        self.report_generator = ReportCardGenerator(school_name, school_logo_path)
        self.chart_generator = ChartGenerator()
        self.policy_manager = PolicyManager()
    
    def add_student(self, student: Student):
        """Add a student to the system"""
        self.students[student.student_id] = student
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """Retrieve a student by ID"""
        return self.students.get(student_id)
    
    def load_students_from_json(self, json_path: str):
        """Load students from a JSON file"""
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for student_data in data:
            subjects = [
                SubjectMark(**subj) for subj in student_data.get('subjects', [])
            ]
            student = Student(
                student_id=student_data['student_id'],
                name=student_data['name'],
                class_name=student_data['class_name'],
                section=student_data['section'],
                roll_number=student_data['roll_number'],
                academic_year=student_data.get('academic_year', '2024-2025'),
                subjects=subjects,
                attendance_percentage=student_data.get('attendance_percentage', 0.0),
                remarks=student_data.get('remarks', '')
            )
            self.add_student(student)
    
    def apply_policy_corrections(self, policy_document_path: str):
        """Apply policy corrections from a document"""
        self.policy_manager.load_policies(policy_document_path)
        corrections = self.policy_manager.get_corrections()
        
        for student_id, student in self.students.items():
            for correction in corrections:
                if correction.matches_student(student):
                    correction.apply(student)
    
    def generate_report_card(self, student_id: str, output_path: str):
        """Generate PDF report card for a student"""
        student = self.get_student(student_id)
        if not student:
            raise ValueError(f"Student with ID {student_id} not found")
        
        return self.report_generator.generate_report_card(student, output_path)
    
    def generate_charts(self, student_id: str, output_dir: str):
        """Generate subject-wise charts for a student"""
        student = self.get_student(student_id)
        if not student:
            raise ValueError(f"Student with ID {student_id} not found")
        
        return self.chart_generator.generate_student_charts(student, output_dir)
    
    def generate_all_reports(self, output_dir: str):
        """Generate report cards and charts for all students"""
        os.makedirs(output_dir, exist_ok=True)
        
        for student_id, student in self.students.items():
            # Generate report card
            report_path = os.path.join(output_dir, f"{student_id}_report_card.pdf")
            self.generate_report_card(student_id, report_path)
            
            # Generate charts
            chart_dir = os.path.join(output_dir, f"{student_id}_charts")
            self.generate_charts(student_id, chart_dir)
        
        print(f"Generated reports for {len(self.students)} students in {output_dir}")


def main():
    """Main entry point for the application"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Student Mark Management Platform')
    parser.add_argument('--students', type=str, required=True,
                       help='Path to JSON file containing student data')
    parser.add_argument('--policies', type=str,
                       help='Path to policy corrections document')
    parser.add_argument('--output', type=str, default='output',
                       help='Output directory for reports')
    parser.add_argument('--school-name', type=str,
                       default='Academic Excellence School',
                       help='Name of the school')
    parser.add_argument('--logo', type=str,
                       help='Path to school logo image')
    
    args = parser.parse_args()
    
    # Initialize manager
    manager = StudentMarkManager(school_name=args.school_name,
                                 school_logo_path=args.logo)
    
    # Load students
    print(f"Loading students from {args.students}...")
    manager.load_students_from_json(args.students)
    
    # Apply policy corrections if provided
    if args.policies:
        print(f"Applying policy corrections from {args.policies}...")
        manager.apply_policy_corrections(args.policies)
    
    # Generate all reports
    print(f"Generating reports in {args.output}...")
    manager.generate_all_reports(args.output)
    
    print("Report generation completed successfully!")


if __name__ == "__main__":
    main()

