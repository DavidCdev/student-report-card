# Student Mark Management Platform

A comprehensive Python application for managing student marks, generating branded PDF report cards, creating subject-wise performance charts, and applying policy-based corrections.

## Features

### Core Functionality

1. **Multi-page Branded PDF Report Cards**
   - Professional, branded design with school logo support
   - Multi-page layout with student information, marks table, and grading legend
   - Automatic grade calculation based on percentage
   - Customizable school branding

2. **Subject-wise Performance Charts**
   - Bar charts showing marks obtained vs maximum marks
   - Pie charts displaying grade distribution
   - Line charts showing percentage trends across subjects
   - Comparison charts for visual analysis
   - All charts exported as high-resolution PNG and combined PDF

3. **Policy Corrections System**
   - Apply corrections from text-based policy documents
   - Support for multiple correction types: add, multiply, set, round_up
   - Pattern-based matching for students, classes, or subjects
   - Flexible policy application rules

4. **Windows Executable**
   - PyInstaller configuration for standalone Windows executable
   - No Python installation required for end users
   - Single-file distribution

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Install PyInstaller for executable creation:
```bash
pip install pyinstaller
```

## Usage

### Basic Workflow

#### Step 1: Prepare Student Data

Create a JSON file with student information. See `sample_students.json` for format:

```json
[
  {
    "student_id": "STU001",
    "name": "John Doe",
    "class_name": "10",
    "section": "A",
    "roll_number": "101",
    "academic_year": "2024-2025",
    "attendance_percentage": 95.5,
    "remarks": "Excellent performance.",
    "subjects": [
      {
        "subject_name": "Mathematics",
        "marks_obtained": 85.0,
        "max_marks": 100.0
      }
    ]
  }
]
```

#### Step 2: (Optional) Prepare Policy Corrections

Create a policy document (text file) with correction rules. See `sample_policies.txt` for format:

```
# Add 2 bonus marks to all students in Mathematics
ADD|SUBJECT:Mathematics|2.0|Bonus marks for Mathematics

# Add 1 mark to all students in Class 10
ADD|CLASS:10|1.0|Class 10 bonus marks
```

**Policy Format:**
- `TYPE|PATTERN|VALUE|DESCRIPTION`
- Types: `ADD`, `MULTIPLY`, `SET`, `ROUND_UP`
- Patterns: `STUDENT_ID:pattern`, `CLASS:pattern`, `SUBJECT:pattern`

#### Step 3: Run the Application

**Command Line Interface:**

```bash
python student_mark_manager.py --students sample_students.json --output reports
```

**With Policy Corrections:**

```bash
python student_mark_manager.py --students sample_students.json --policies sample_policies.txt --output reports
```

**With Custom School Name and Logo:**

```bash
python student_mark_manager.py --students sample_students.json --school-name "My School" --logo school_logo.png --output reports
```

#### Step 4: View Generated Reports

The application generates:
- PDF report cards: `{student_id}_report_card.pdf`
- Chart directory: `{student_id}_charts/` containing:
  - Bar chart (PNG)
  - Pie chart (PNG)
  - Line chart (PNG)
  - Comparison chart (PNG)
  - Combined PDF with all charts

### Programmatic Usage

```python
from student_mark_manager import StudentMarkManager, Student, SubjectMark

# Initialize manager
manager = StudentMarkManager(school_name="My School")

# Load students from JSON
manager.load_students_from_json("students.json")

# Apply policy corrections
manager.apply_policy_corrections("policies.txt")

# Generate report for specific student
manager.generate_report_card("STU001", "output/report.pdf")

# Generate charts for specific student
manager.generate_charts("STU001", "output/charts")

# Generate all reports
manager.generate_all_reports("output")
```

## Building Windows Executable

### Using PyInstaller

1. Ensure PyInstaller is installed:
```bash
pip install pyinstaller
```

2. Build the executable using the provided spec file:
```bash
pyinstaller build_executable.spec
```

3. The executable will be created in the `dist` folder:
   - `dist/StudentMarkManager.exe`

### Running the Executable

```bash
StudentMarkManager.exe --students sample_students.json --output reports
```

## Project Structure

```
student-report-card/
├── student_mark_manager.py    # Main application module
├── report_generator.py         # PDF report card generation
├── chart_generator.py          # Matplotlib chart generation
├── policy_manager.py           # Policy corrections system
├── requirements.txt            # Python dependencies
├── build_executable.spec       # PyInstaller configuration
├── sample_students.json        # Sample student data
├── sample_policies.txt         # Sample policy corrections
└── README.md                   # This file
```

## Special Features

### 1. Automatic Grade Calculation

Grades are automatically calculated based on percentage:
- A+: 90-100%
- A: 80-89%
- B+: 70-79%
- B: 60-69%
- C+: 50-59%
- C: 40-49%
- F: Below 40%

### 2. Branded Report Cards

- Customizable school name and logo
- Professional color scheme
- Multi-page layout with:
  - Student information page
  - Detailed marks table
  - Overall performance summary
  - Grading system legend

### 3. Comprehensive Charts

- **Bar Chart**: Visual comparison of marks obtained vs maximum marks with percentage labels
- **Pie Chart**: Grade distribution across all subjects
- **Line Chart**: Percentage trend with grade threshold lines
- **Comparison Chart**: Side-by-side comparison of obtained and maximum marks

### 4. Flexible Policy System

- Pattern-based matching using regular expressions
- Multiple correction types
- Can target specific students, classes, or subjects
- Supports complex correction rules

### 5. Batch Processing

- Process multiple students at once
- Generate all reports and charts in a single run
- Organized output directory structure

## Command Line Arguments

```
--students PATH       Path to JSON file containing student data (required)
--policies PATH       Path to policy corrections document (optional)
--output PATH         Output directory for reports (default: output)
--school-name NAME    Name of the school (default: Academic Excellence School)
--logo PATH           Path to school logo image (optional)
```

## Grading Guidelines

The system follows standard grading guidelines:
- Grades are calculated automatically based on percentage
- Marks are capped at maximum marks (cannot exceed)
- Overall percentage is calculated as weighted average
- Attendance percentage is tracked separately

## Error Handling

- Validates student data before processing
- Handles missing files gracefully
- Provides informative error messages
- Continues processing even if individual students fail

## Dependencies

- **reportlab**: PDF generation
- **matplotlib**: Chart creation
- **numpy**: Numerical operations
- **pyinstaller**: Executable creation (optional)

