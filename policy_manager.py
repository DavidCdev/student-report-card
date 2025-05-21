"""
Policy Manager Module
Applies policy corrections from documents to student marks
"""

import re
from typing import List, Optional
from dataclasses import dataclass
from student_mark_manager import Student, SubjectMark


@dataclass
class PolicyCorrection:
    """Represents a policy correction rule"""
    student_id_pattern: Optional[str] = None
    class_name_pattern: Optional[str] = None
    subject_name_pattern: Optional[str] = None
    correction_type: str = "add"  # "add", "multiply", "set", "round_up"
    correction_value: float = 0.0
    description: str = ""
    
    def matches_student(self, student: Student) -> bool:
        """Check if this correction applies to the student"""
        if self.student_id_pattern:
            if not re.search(self.student_id_pattern, student.student_id, re.IGNORECASE):
                return False
        
        if self.class_name_pattern:
            if not re.search(self.class_name_pattern, student.class_name, re.IGNORECASE):
                return False
        
        return True
    
    def matches_subject(self, subject: SubjectMark) -> bool:
        """Check if this correction applies to the subject"""
        if self.subject_name_pattern:
            return bool(re.search(self.subject_name_pattern, subject.subject_name, re.IGNORECASE))
        return True
    
    def apply(self, student: Student):
        """Apply the correction to the student's marks"""
        import math
        for subject in student.subjects:
            if self.matches_subject(subject):
                original_marks = subject.marks_obtained
                
                if self.correction_type == "add":
                    subject.marks_obtained += self.correction_value
                elif self.correction_type == "multiply":
                    subject.marks_obtained *= self.correction_value
                elif self.correction_type == "set":
                    subject.marks_obtained = self.correction_value
                elif self.correction_type == "round_up":
                    subject.marks_obtained = math.ceil(subject.marks_obtained)
                
                # Ensure marks don't exceed max marks
                subject.marks_obtained = min(subject.marks_obtained, subject.max_marks)
                
                # Recalculate percentage and grade
                if subject.max_marks > 0:
                    subject.percentage = (subject.marks_obtained / subject.max_marks) * 100
                    subject.grade = SubjectMark._calculate_grade(subject.percentage)


class PolicyManager:
    """Manages and applies policy corrections"""
    
    def __init__(self):
        """Initialize the policy manager"""
        self.corrections: List[PolicyCorrection] = []
    
    def load_policies(self, policy_file_path: str):
        """
        Load policies from a text document
        
        Expected format:
        - Lines starting with # are comments
        - Policy format: TYPE|PATTERN|VALUE|DESCRIPTION
        - Example: ADD|STUDENT_ID:.*|5.0|Add 5 marks to all students
        """
        with open(policy_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            try:
                # Parse policy line
                parts = line.split('|')
                if len(parts) < 3:
                    continue
                
                correction_type = parts[0].strip().upper()
                pattern = parts[1].strip()
                value = float(parts[2].strip())
                description = parts[3].strip() if len(parts) > 3 else ""
                
                # Determine what pattern applies to
                student_pattern = None
                class_pattern = None
                subject_pattern = None
                
                if pattern.startswith('STUDENT_ID:'):
                    student_pattern = pattern.replace('STUDENT_ID:', '').strip()
                elif pattern.startswith('CLASS:'):
                    class_pattern = pattern.replace('CLASS:', '').strip()
                elif pattern.startswith('SUBJECT:'):
                    subject_pattern = pattern.replace('SUBJECT:', '').strip()
                else:
                    # Default to student ID pattern
                    student_pattern = pattern
                
                correction = PolicyCorrection(
                    student_id_pattern=student_pattern,
                    class_name_pattern=class_pattern,
                    subject_name_pattern=subject_pattern,
                    correction_type=correction_type.lower(),
                    correction_value=value,
                    description=description
                )
                
                self.corrections.append(correction)
                
            except Exception as e:
                print(f"Warning: Could not parse policy line {line_num}: {line}")
                print(f"Error: {e}")
                continue
    
    def get_corrections(self) -> List[PolicyCorrection]:
        """Get all loaded corrections"""
        return self.corrections
    
    def add_correction(self, correction: PolicyCorrection):
        """Add a correction manually"""
        self.corrections.append(correction)
    
    def apply_all_corrections(self, student: Student):
        """Apply all matching corrections to a student"""
        for correction in self.corrections:
            if correction.matches_student(student):
                correction.apply(student)

