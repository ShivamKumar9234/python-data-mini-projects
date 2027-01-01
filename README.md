# Python Data Mini-Projects

A collection of hands-on Python projects built to practice core programming, file handling, data cleaning, and exploratory data analysis (EDA).

## Projects List

### 1. Student Grade & CGPA Manager (`student-grade-manager/`)
A CLI-based student record and CGPA management system built using Python (`json`, `os`).

**Features:**
- Add, view, search, and delete student records stored persistently in `students.json`.
- Calculates subject-wise Letter Grades (`AA` to `FF`), Grade Points (10-point scale), Earned Grade Points (EGP), and weighted CGPA based on subject credits.
- Class Analytics dashboard showing class average CGPA, topper, lowest CGPA, and pass/fail counts.

**How to Run:**
```bash
cd student-grade-manager
python main.py
```

### 2. Automated Data Cleaner (`automated-data-cleaner/`)
A CLI-based data cleaning and audit utility built with Python and `pandas` for messy quick-commerce/delivery order datasets (`sample_messy.csv`).

**Features:**
- Raw data audit (row/column counts, nulls, exact duplicates, sample rows) and normalized column/string casing.
- Safe numeric & date parsing (`order_amount`, `delivery_mins`, `order_date`) with anomaly flags (`amount_issue_flag`, `delivery_outlier_flag`).
- Median imputation for missing numeric values and `"Unknown"` fallback for missing `city`.
- Exports `output/cleaned_orders.csv` and a full JSON trail in `output/audit_report.json`.

**How to Run:**
```bash
cd automated-data-cleaner
python cleaner.py
```

### 3. Exploratory Data Analysis & Visualization (`exploratory-data-science/`)
A standalone Python EDA and visualization script built with `pandas` and `matplotlib` that analyzes the cleaned quick-commerce delivery orders dataset (`data/cleaned_orders.csv`) and exports audit-ready charts.

**Features:**
- Dataset overview including shape, missing-value counts, and numeric summary statistics (`order_amount`, `delivery_mins`).
- Group-by business breakdowns for city-wise and category-wise revenue, order counts, average delivery times, and payment status distribution.
- Automated anomaly audit highlighting non-positive order amounts, extreme delivery-time outliers (> 180 mins), duplicate `order_id` entries, missing `order_date` values, and invalid/corrupted `payment_status` entries.
- Headless `matplotlib` (`Agg` backend) chart generation exporting 4 PNG visualizations (`revenue_by_city.png`, `revenue_by_category.png`, `delivery_time_audit.png`, `payment_status_counts.png`) to `charts/`.

**How to Run:**
```bash
cd exploratory-data-science
python eda.py
```