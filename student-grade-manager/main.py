"""
VNIT-Style Student Grade & CGPA Manager
========================================
A complete CLI-based student management system with VNIT grading scheme
Features: Add, View, Search, Delete Students, and Class Analytics with CGPA calculation
"""

import json
import os

FILE_NAME = "students.json"

# ============================================================================
# DATA MANAGEMENT FUNCTIONS
# ============================================================================

def load_data():
    """
    Load student data from JSON file.
    Handles missing files and corrupt JSON gracefully.
    Returns empty dict if file doesn't exist or is corrupt.
    """
    if not os.path.exists(FILE_NAME):
        return {}
    
    with open(FILE_NAME, "r") as file:
        try:
            data = json.load(file)
            # Backward compatibility: convert old 'marks' format to 'subjects' format
            for roll_no, info in data.items():
                if "marks" in info and "subjects" not in info:
                    # Old format detected - convert to new format with default credits
                    subjects = {}
                    for subject_name, marks_value in info["marks"].items():
                        subjects[subject_name] = {
                            "marks": marks_value,
                            "credits": 4  # Default credit value for backward compatibility
                        }
                    info["subjects"] = subjects
                    del info["marks"]
            return data
        except (json.JSONDecodeError, ValueError, KeyError):
            # Return empty dict if JSON is corrupt or has unexpected structure
            print("Warning: students.json file is corrupt or invalid. Starting fresh.")
            return {}


def save_data(data):
    """
    Save student data to JSON file with proper formatting.
    """
    with open(FILE_NAME, "w") as file:
        json.dump(data, file, indent=4)


# ============================================================================
# VNIT GRADING SYSTEM FUNCTIONS
# ============================================================================

def get_grade_info(marks):
    """
    Convert marks to VNIT grade letter and grade point (10-point scale).
    
    Args:
        marks (float): Marks obtained (0-100)
    
    Returns:
        tuple: (letter_grade, grade_point)
    """
    if marks >= 90:
        return ("AA", 10)
    elif marks >= 80:
        return ("AB", 9)
    elif marks >= 70:
        return ("BB", 8)
    elif marks >= 60:
        return ("BC", 7)
    elif marks >= 50:
        return ("CC", 6)
    elif marks >= 45:
        return ("CD", 5)
    elif marks >= 40:
        return ("DD", 4)
    else:
        return ("FF", 0)


def calculate_cgpa(subjects_dict):
    """
    Calculate CGPA based on VNIT grading system.
    
    Args:
        subjects_dict (dict): Dictionary of subjects with marks and credits
                             Format: {"SubjectName": {"marks": 85, "credits": 5}}
    
    Returns:
        dict: Contains total_credits, total_egp, cgpa, and has_fail flag
    """
    total_credits = 0
    total_egp = 0
    has_fail = False
    
    for subject_info in subjects_dict.values():
        marks = subject_info["marks"]
        credits = subject_info["credits"]
        
        # Get grade information
        letter_grade, grade_point = get_grade_info(marks)
        
        # Check for fail grade
        if letter_grade == "FF":
            has_fail = True
        
        # Calculate EGP (Earned Grade Points)
        egp = credits * grade_point
        
        total_credits += credits
        total_egp += egp
    
    # Calculate CGPA (handle division by zero)
    if total_credits > 0:
        cgpa = round(total_egp / total_credits, 2)
    else:
        cgpa = 0.0
    
    return {
        "total_credits": total_credits,
        "total_egp": total_egp,
        "cgpa": cgpa,
        "has_fail": has_fail
    }


# ============================================================================
# MENU OPTION FUNCTIONS
# ============================================================================

def add_student(data):
    """
    Add a new student with subjects, credits, and marks.
    Validates all inputs and saves immediately to JSON file.
    """
    print("\n" + "="*60)
    print("ADD NEW STUDENT")
    print("="*60)
    
    # Get and validate Roll Number
    while True:
        roll_no = input("Enter Roll Number (e.g., BT25CSE008): ").strip().upper()
        if not roll_no:
            print("❌ Roll number cannot be empty! Please try again.")
            continue
        if roll_no in data:
            print(f"❌ Error: Roll number '{roll_no}' already exists!")
            return
        break
    
    # Get and validate Name
    while True:
        name = input("Enter Student Name: ").strip()
        if not name:
            print("❌ Name cannot be empty! Please try again.")
            continue
        break
    
    # Getting number of subjects
    while True:
        try:
            num_subjects = int(input("Enter number of subjects: "))
            if num_subjects > 0:
                break
            else:
                print("❌ Number of subjects must be greater than 0!")
        except ValueError:
            print("❌ Invalid input! Please enter a valid integer.")
    
    # Collecting subject details
    subjects = {}
    print(f"\nEnter details for {num_subjects} subjects:")
    print("-" * 60)
    
    for i in range(num_subjects):
        print(f"\nSubject {i+1}:")
        
        # Subject name
        while True:
            subject_name = input("  Subject Name: ").strip()
            if not subject_name:
                print("  ❌ Subject name cannot be empty!")
                continue
            # Check for duplicate subject (case-insensitive)
            if any(s.lower() == subject_name.lower() for s in subjects):
                print("  ❌ Subject already added! Enter a different subject.")
                continue
            break
        
        # Credits
        while True:
            try:
                credits = int(input("  Credits: "))
                if credits > 0:
                    break
                else:
                    print("  ❌ Credits must be greater than 0!")
            except ValueError:
                print("  ❌ Invalid input! Please enter a valid integer.")
        
        # Marks
        while True:
            try:
                marks = float(input("  Marks (0-100): "))
                if 0 <= marks <= 100:
                    break
                else:
                    print("  ❌ Marks must be between 0 and 100!")
            except ValueError:
                print("  ❌ Invalid input! Please enter a valid number.")
        
        # Store subject data
        subjects[subject_name] = {
            "marks": marks,
            "credits": credits
        }
    
    # Save student data
    data[roll_no] = {
        "name": name,
        "subjects": subjects
    }
    
    save_data(data)
    print("\n" + "="*60)
    print(f"✅ Student '{name}' (Roll No: {roll_no}) added successfully!")
    print("="*60)


def view_all_students(data):
    """
    Display a clean tabular report of all students with their CGPA.
    Shows: Roll No, Name, Total Credits, Total EGP, and CGPA
    """
    if not data:
        print("\n❌ No student records found.")
        return
    
    print("\n" + "="*90)
    print("ALL STUDENTS - CGPA REPORT")
    print("="*90)
    print(f"{'Roll No':<15} {'Name':<20} {'Total Credits':<15} {'Total EGP':<12} {'CGPA':<8}")
    print("-"*90)
    
    for roll_no, info in data.items():
        name = info["name"]
        subjects = info.get("subjects", {})
        
        # Calculate CGPA
        cgpa_data = calculate_cgpa(subjects)
        
        print(f"{roll_no:<15} {name:<20} {cgpa_data['total_credits']:<15} "
              f"{cgpa_data['total_egp']:<12} {cgpa_data['cgpa']:<8.2f}")
    
    print("="*90)


def search_student(data):
    """
    Search for a student by Roll Number and display detailed VNIT-style grade card.
    Shows subject-wise breakdown with grades, grade points, and EGP.
    """
    if not data:
        print("\n❌ No student records found.")
        return
    
    print("\n" + "="*60)
    print("SEARCH STUDENT")
    print("="*60)
    
    roll_no = input("Enter Roll Number to search: ").strip().upper()
    
    if roll_no not in data:
        print(f"\n❌ Student with Roll No '{roll_no}' not found.")
        return
    
    # Get student info
    student = data[roll_no]
    name = student["name"]
    subjects = student.get("subjects", {})
    
    # Calculate CGPA
    cgpa_data = calculate_cgpa(subjects)
    
    # Display Grade Card
    print("\n" + "="*90)
    print("GRADE CARD")
    print("="*90)
    print(f"Name       : {name}")
    print(f"Roll No    : {roll_no}")
    print("-"*90)
    print(f"{'Subject':<20} {'Credits':<10} {'Marks':<10} {'Grade':<8} {'Grade Point':<13} {'EGP':<8}")
    print("-"*90)
    
    for subject_name, subject_info in subjects.items():
        marks = subject_info["marks"]
        credits = subject_info["credits"]
        
        # Get grade info
        letter_grade, grade_point = get_grade_info(marks)
        egp = credits * grade_point
        
        print(f"{subject_name:<20} {credits:<10} {marks:<10.2f} {letter_grade:<8} "
              f"{grade_point:<13} {egp:<8}")
    
    print("-"*90)
    print(f"{'TOTAL':<20} {cgpa_data['total_credits']:<10} {'':<10} {'':<8} "
          f"{'':<13} {cgpa_data['total_egp']:<8}")
    print("="*90)
    print(f"CGPA: {cgpa_data['cgpa']:.2f} / 10.0")
    
    if cgpa_data['has_fail']:
        print("Status: ❌ FAIL (Has FF grade in one or more subjects)")
    else:
        print("Status: ✅ PASS")
    
    print("="*90)


def delete_student(data):
    """
    Delete a student record after confirmation.
    Updates the JSON file immediately after deletion.
    """
    if not data:
        print("\n❌ No student records found.")
        return
    
    print("\n" + "="*60)
    print("DELETE STUDENT")
    print("="*60)
    
    roll_no = input("Enter Roll Number to delete: ").strip().upper()
    
    if roll_no not in data:
        print(f"\n❌ Student with Roll No '{roll_no}' not found.")
        return
    
    # Show student details before deletion
    student_name = data[roll_no]["name"]
    print(f"\nStudent Found: {student_name} (Roll No: {roll_no})")
    
    # Confirmation
    while True:
        confirm = input("Are you sure you want to delete this student? (y/n): ").strip().lower()
        if confirm in ['y', 'n']:
            break
        print("❌ Invalid input! Please enter 'y' or 'n'.")
    
    if confirm == 'y':
        del data[roll_no]
        save_data(data)
        print(f"\n✅ Student '{student_name}' (Roll No: {roll_no}) deleted successfully!")
    else:
        print("\n❌ Deletion cancelled.")


def class_summary(data):
    """
    Display class analytics and summary statistics.
    Shows: Total students, Average CGPA, Topper, Lowest CGPA, Pass/Fail count.
    """
    if not data:
        print("\n❌ No student records found.")
        return
    
    print("\n" + "="*70)
    print("CLASS SUMMARY / ANALYTICS")
    print("="*70)
    
    total_students = len(data)
    cgpa_list = []
    pass_count = 0
    fail_count = 0
    topper = None
    lowest = None
    max_cgpa = -1
    min_cgpa = 11  # Initialize with value higher than max possible CGPA
    
    # Calculate statistics
    for roll_no, info in data.items():
        subjects = info.get("subjects", {})
        cgpa_data = calculate_cgpa(subjects)
        cgpa = cgpa_data["cgpa"]
        
        cgpa_list.append(cgpa)
        
        # Pass/Fail count
        if cgpa_data["has_fail"]:
            fail_count += 1
        else:
            pass_count += 1
        
        # Find topper
        if cgpa > max_cgpa:
            max_cgpa = cgpa
            topper = {
                "roll_no": roll_no,
                "name": info["name"],
                "cgpa": cgpa
            }
        
        # Find lowest CGPA
        if cgpa < min_cgpa:
            min_cgpa = cgpa
            lowest = {
                "roll_no": roll_no,
                "name": info["name"],
                "cgpa": cgpa
            }
    
    # Calculate average CGPA
    avg_cgpa = round(sum(cgpa_list) / len(cgpa_list), 2) if cgpa_list else 0.0
    
    # Display summary
    print(f"\n📊 Total Students       : {total_students}")
    print(f"📈 Class Average CGPA   : {avg_cgpa:.2f} / 10.0")
    print("-"*70)
    
    if topper:
        print(f"🏆 Topper (Highest CGPA):")
        print(f"   Name    : {topper['name']}")
        print(f"   Roll No : {topper['roll_no']}")
        print(f"   CGPA    : {topper['cgpa']:.2f} / 10.0")
    
    print("-"*70)
    
    if lowest:
        print(f"📉 Lowest CGPA:")
        print(f"   Name    : {lowest['name']}")
        print(f"   Roll No : {lowest['roll_no']}")
        print(f"   CGPA    : {lowest['cgpa']:.2f} / 10.0")
    
    print("-"*70)
    print(f"✅ Pass Count           : {pass_count}")
    print(f"❌ Fail Count           : {fail_count}")
    print("="*70)


# ============================================================================
# MAIN PROGRAM
# ============================================================================

def main():
    """
    Main program loop - displays menu and handles user choices.
    """
    # Load data at startup
    data = load_data()
    
    while True:
        print("\n" + "="*60)
        print("🎓STUDENT GRADE & CGPA MANAGER")
        print("="*60)
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Delete Student")
        print("5. Class Summary (Analytics)")
        print("6. Exit")
        print("="*60)
        
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == "1":
            add_student(data)
        elif choice == "2":
            view_all_students(data)
        elif choice == "3":
            search_student(data)
        elif choice == "4":
            delete_student(data)
        elif choice == "5":
            class_summary(data)
        elif choice == "6":
            print("\n" + "="*60)
            print("👋 Exiting... Goodbye!")
            print("="*60)
            break
        else:
            print("\n❌ Invalid choice! Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()