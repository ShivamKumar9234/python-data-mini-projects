# Python Data Mini-Projects

A collection of hands-on Python projects built to practice core programming, file handling, data cleaning, and exploratory data analysis (EDA).

## Projects List

### 1. Student Grade & CGPA Manager (`student-grade-manager/`)
A CLI-based student record and CGPA management system built using Python (`json`, `os`).
- **Features:**
  - Add, view, search, and delete student records stored persistently in `students.json`.
  - Calculates subject-wise Letter Grades (`AA` to `FF`), Grade Points (10-point scale), Earned Grade Points (EGP), and weighted CGPA based on subject credits.
  - Class Analytics dashboard showing class average CGPA, topper, lowest CGPA, and pass/fail counts.
- **How to Run:**
  ```bash
  cd student-grade-manager
  python main.py
