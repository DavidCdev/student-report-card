"""
Report Card Generator Module
Generates multi-page, branded PDF report cards
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from typing import Optional
import os
from student_mark_manager import Student


class ReportCardGenerator:
    """Generates branded PDF report cards for students"""
    
    def __init__(self, school_name: str, logo_path: Optional[str] = None):
        """
        Initialize the report card generator
        
        Args:
            school_name: Name of the school
            logo_path: Path to school logo image
        """
        self.school_name = school_name
        self.logo_path = logo_path
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the report card"""
        # School header style
        self.styles.add(ParagraphStyle(
            name='SchoolHeader',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Report card title style
        self.styles.add(ParagraphStyle(
            name='ReportTitle',
            parent=self.styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#283593'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Student info style
        self.styles.add(ParagraphStyle(
            name='StudentInfo',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            alignment=TA_LEFT,
            fontName='Helvetica'
        ))
        
        # Subject header style
        self.styles.add(ParagraphStyle(
            name='SubjectHeader',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.white,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Grade style
        self.styles.add(ParagraphStyle(
            name='GradeStyle',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#1b5e20'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
    
    def _create_header(self, canvas_obj, doc):
        """Create header with school logo and name"""
        canvas_obj.saveState()
        
        # Draw header background
        canvas_obj.setFillColor(colors.HexColor('#e3f2fd'))
        canvas_obj.rect(0, letter[1] - 1.2*inch, letter[0], 1.2*inch, fill=1)
        
        # Add logo if available
        if self.logo_path and os.path.exists(self.logo_path):
            try:
                logo = Image(self.logo_path, width=0.8*inch, height=0.8*inch)
                logo.drawOn(canvas_obj, 0.5*inch, letter[1] - 1.0*inch)
            except:
                pass
        
        # School name
        canvas_obj.setFillColor(colors.HexColor('#1a237e'))
        canvas_obj.setFont("Helvetica-Bold", 20)
        canvas_obj.drawCentredString(letter[0]/2, letter[1] - 0.7*inch, self.school_name)
        
        # Report card subtitle
        canvas_obj.setFont("Helvetica", 12)
        canvas_obj.setFillColor(colors.HexColor('#424242'))
        canvas_obj.drawCentredString(letter[0]/2, letter[1] - 0.95*inch, "STUDENT REPORT CARD")
        
        canvas_obj.restoreState()
    
    def _create_footer(self, canvas_obj, doc):
        """Create footer with page number"""
        canvas_obj.saveState()
        canvas_obj.setFont('Helvetica', 9)
        canvas_obj.setFillColor(colors.grey)
        page_num = canvas_obj.getPageNumber()
        text = f"Page {page_num}"
        canvas_obj.drawCentredString(letter[0]/2, 0.5*inch, text)
        canvas_obj.restoreState()
    
    def _create_student_info_table(self, student: Student) -> Table:
        """Create student information table"""
        data = [
            ['Student Information', ''],
            ['Student ID:', student.student_id],
            ['Name:', student.name],
            ['Class:', f"{student.class_name} - {student.section}"],
            ['Roll Number:', student.roll_number],
            ['Academic Year:', student.academic_year],
            ['Attendance:', f"{student.attendance_percentage:.1f}%"]
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#283593')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#e3f2fd')),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 1), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
        ]))
        
        return table
    
    def _create_marks_table(self, student: Student) -> Table:
        """Create marks table for all subjects"""
        # Header row
        data = [['Subject', 'Marks Obtained', 'Max Marks', 'Percentage', 'Grade']]
        
        # Subject rows
        for subject in student.subjects:
            data.append([
                subject.subject_name,
                f"{subject.marks_obtained:.1f}",
                f"{subject.max_marks:.1f}",
                f"{subject.percentage:.2f}%",
                subject.grade
            ])
        
        # Total row
        total_obtained = sum(s.marks_obtained for s in student.subjects)
        total_max = sum(s.max_marks for s in student.subjects)
        overall_percentage = student.calculate_overall_percentage()
        overall_grade = student.get_overall_grade()
        
        data.append([
            'TOTAL',
            f"{total_obtained:.1f}",
            f"{total_max:.1f}",
            f"{overall_percentage:.2f}%",
            overall_grade
        ])
        
        table = Table(data, colWidths=[2.5*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1*inch])
        
        # Style the table
        style = TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#283593')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f5f5f5')]),
            
            # Total row style
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#1a237e')),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.whitesmoke),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 11),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        
        table.setStyle(style)
        return table
    
    def _create_summary_section(self, student: Student) -> list:
        """Create summary section with overall performance"""
        elements = []
        
        # Overall performance box
        overall_percentage = student.calculate_overall_percentage()
        overall_grade = student.get_overall_grade()
        
        summary_data = [
            ['Overall Performance', ''],
            ['Overall Percentage:', f"{overall_percentage:.2f}%"],
            ['Overall Grade:', overall_grade],
            ['Attendance:', f"{student.attendance_percentage:.1f}%"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 2.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1b5e20')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 1), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#e8f5e9')])
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Remarks section
        if student.remarks:
            remarks_para = Paragraph(
                f"<b>Remarks:</b> {student.remarks}",
                self.styles['StudentInfo']
            )
            elements.append(remarks_para)
            elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def generate_report_card(self, student: Student, output_path: str) -> str:
        """
        Generate a multi-page PDF report card for a student
        
        Args:
            student: Student object with all information
            output_path: Path where the PDF will be saved
            
        Returns:
            Path to the generated PDF file
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1.5*inch,
            bottomMargin=0.75*inch
        )
        
        # Build the story (content)
        story = []
        
        # Title
        title = Paragraph("ACADEMIC REPORT CARD", self.styles['ReportTitle'])
        story.append(title)
        story.append(Spacer(1, 0.2*inch))
        
        # Student information
        student_info_table = self._create_student_info_table(student)
        story.append(student_info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Marks table
        marks_table = self._create_marks_table(student)
        story.append(marks_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Summary section
        summary_elements = self._create_summary_section(student)
        story.extend(summary_elements)
        
        # Page break for additional pages if needed
        story.append(PageBreak())
        
        # Grade legend page
        legend_data = [
            ['Grade', 'Percentage Range', 'Description'],
            ['A+', '90% - 100%', 'Outstanding'],
            ['A', '80% - 89%', 'Excellent'],
            ['B+', '70% - 79%', 'Very Good'],
            ['B', '60% - 69%', 'Good'],
            ['C+', '50% - 59%', 'Satisfactory'],
            ['C', '40% - 49%', 'Pass'],
            ['F', 'Below 40%', 'Fail']
        ]
        
        legend_table = Table(legend_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
        legend_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#283593')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
        ]))
        
        legend_title = Paragraph("GRADING SYSTEM", self.styles['ReportTitle'])
        story.append(legend_title)
        story.append(Spacer(1, 0.3*inch))
        story.append(legend_table)
        
        # Build PDF with header and footer
        doc.build(story, onFirstPage=self._create_header, onLaterPages=self._create_header)
        
        return output_path

