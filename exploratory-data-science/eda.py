import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Use non-GUI backend for headless/terminal runs
import matplotlib.pyplot as plt

# Resolve path relative to this script's location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, "data", "cleaned_orders.csv")
CHARTS_DIR = os.path.join(SCRIPT_DIR, "charts")

# Valid payment status values
VALID_PAYMENT_STATUSES = {"Paid", "Pending", "Failed"}


def load_data(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Cleaned dataset not found: {path}")
    df = pd.read_csv(path)
    df["order_amount"] = pd.to_numeric(df["order_amount"], errors="coerce")
    df["delivery_mins"] = pd.to_numeric(df["delivery_mins"], errors="coerce")
    return df


def print_overview(df: pd.DataFrame) -> None:
    print("=" * 60)
    print("EDA OVERVIEW")
    print("=" * 60)
    print(f"Rows: {df.shape[0]} | Columns: {df.shape[1]}")
    print("Columns:", list(df.columns))
    print("\nMissing values:")
    print(df.isna().sum())
    print("\nNumeric summary:")
    print(df[["order_amount", "delivery_mins"]].describe().round(2))


def print_breakdowns(df: pd.DataFrame) -> None:
    print("\n" + "=" * 60)
    print("GROUP-BY BREAKDOWNS")
    print("=" * 60)
    
    # City summary
    city_summary = df.groupby("city", dropna=False).agg(
        order_count=("order_id", "count"),
        total_revenue=("order_amount", "sum"),
        avg_order_amount=("order_amount", "mean"),
        avg_delivery_mins=("delivery_mins", "mean")
    ).round(2).sort_values("total_revenue", ascending=False)
    
    print("\nCity Summary (sorted by total revenue):")
    print(city_summary.to_string())
    
    # Category summary
    category_summary = df.groupby("category", dropna=False).agg(
        order_count=("order_id", "count"),
        total_revenue=("order_amount", "sum"),
        avg_delivery_mins=("delivery_mins", "mean")
    ).round(2).sort_values("total_revenue", ascending=False)
    
    print("\nCategory Summary (sorted by total revenue):")
    print(category_summary.to_string())
    
    # Payment status counts
    print("\nPayment Status Counts:")
    print(df["payment_status"].value_counts().to_string())


def print_anomaly_audit(df: pd.DataFrame) -> None:
    print("\n" + "=" * 60)
    print("ANOMALY AUDIT")
    print("=" * 60)
    
    # Safely convert flags to boolean if present
    if "amount_issue_flag" in df.columns:
        df["amount_issue_flag"] = df["amount_issue_flag"].fillna(False).astype(bool)
    if "delivery_outlier_flag" in df.columns:
        df["delivery_outlier_flag"] = df["delivery_outlier_flag"].fillna(False).astype(bool)
    
    # Amount issues (order_amount <= 0)
    if "amount_issue_flag" in df.columns:
        amount_issues = df[df["amount_issue_flag"] == True]
        print(f"\nAmount Issues (order_amount <= 0): {len(amount_issues)} rows")
        if len(amount_issues) > 0:
            cols = ["order_id", "city", "category", "order_amount", "delivery_mins", 
                   "payment_status", "order_date", "amount_issue_flag"]
            display_cols = [c for c in cols if c in df.columns]
            print(amount_issues[display_cols].to_string(index=False))
    else:
        # Fallback if flag column doesn't exist
        amount_issues = df[df["order_amount"] <= 0]
        print(f"\nAmount Issues (order_amount <= 0): {len(amount_issues)} rows")
        if len(amount_issues) > 0:
            cols = ["order_id", "city", "category", "order_amount", "delivery_mins", 
                   "payment_status", "order_date"]
            display_cols = [c for c in cols if c in df.columns]
            print(amount_issues[display_cols].to_string(index=False))
    
    # Delivery outliers (delivery_mins > 180 or <= 0)
    if "delivery_outlier_flag" in df.columns:
        delivery_outliers = df[df["delivery_outlier_flag"] == True]
        print(f"\nDelivery Outliers (delivery_mins > 180 or <= 0): {len(delivery_outliers)} rows")
        if len(delivery_outliers) > 0:
            cols = ["order_id", "city", "category", "order_amount", "delivery_mins", 
                   "payment_status", "order_date", "delivery_outlier_flag"]
            display_cols = [c for c in cols if c in df.columns]
            print(delivery_outliers[display_cols].to_string(index=False))
    else:
        # Fallback if flag column doesn't exist
        delivery_outliers = df[(df["delivery_mins"] > 180) | (df["delivery_mins"] <= 0)]
        print(f"\nDelivery Outliers (delivery_mins > 180 or <= 0): {len(delivery_outliers)} rows")
        if len(delivery_outliers) > 0:
            cols = ["order_id", "city", "category", "order_amount", "delivery_mins", 
                   "payment_status", "order_date"]
            display_cols = [c for c in cols if c in df.columns]
            print(delivery_outliers[display_cols].to_string(index=False))
    
    # Duplicate order_id check
    duplicate_ids = df[df.duplicated(subset=["order_id"], keep=False)]
    print(f"\nDuplicate order_id rows: {len(duplicate_ids)} rows")
    if len(duplicate_ids) > 0:
        print(f"Note: {len(duplicate_ids)} rows share duplicate order_id values.")
        print("(Not dropped automatically - review recommended)")
    
    # Missing order_date check
    missing_dates = df["order_date"].isna().sum()
    print(f"\nMissing order_date: {missing_dates} rows")
    
    # Invalid payment status check
    invalid_payment = df[
        df["payment_status"].isna() | 
        ~df["payment_status"].astype(str).str.strip().isin(VALID_PAYMENT_STATUSES)
    ]
    print(f"\nInvalid Payment Status (expected Paid/Pending/Failed): {len(invalid_payment)} rows")
    if len(invalid_payment) > 0:
        cols = ["order_id", "city", "category", "order_amount", "delivery_mins", 
               "payment_status", "order_date"]
        display_cols = [c for c in cols if c in df.columns]
        print(invalid_payment[display_cols].to_string(index=False))
        print("Note: Unexpected values in payment_status may indicate column-shift corruption in the source data.")
    else:
        print("None found.")


def generate_charts(df: pd.DataFrame, output_dir: str = CHARTS_DIR) -> list[str]:
    """Generate presentation-ready charts and save to output directory."""
    os.makedirs(output_dir, exist_ok=True)
    saved_files = []
    
    # Chart a) Revenue by City
    city_revenue = df.groupby("city")["order_amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(city_revenue.index, city_revenue.values, color="steelblue")
    ax.set_title("Total Revenue by City", fontsize=14, fontweight="bold")
    ax.set_xlabel("City", fontsize=12)
    ax.set_ylabel("Total Revenue (₹)", fontsize=12)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    # Add value labels above bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}', ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "revenue_by_city.png")
    plt.savefig(chart_path, dpi=150)
    plt.close()
    saved_files.append(chart_path)
    
    # Chart b) Revenue by Category
    category_revenue = df.groupby("category")["order_amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(category_revenue.index, category_revenue.values, color="steelblue")
    ax.set_title("Total Revenue by Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("Category", fontsize=12)
    ax.set_ylabel("Total Revenue (₹)", fontsize=12)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    # Add value labels above bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}', ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "revenue_by_category.png")
    plt.savefig(chart_path, dpi=150)
    plt.close()
    saved_files.append(chart_path)
    
    # Chart c) Delivery Time Audit (with duplicate order_id handling)
    # Create unique x-tick labels for duplicate order_ids
    order_counts = {}
    x_labels = []
    for order_id in df["order_id"]:
        order_counts[order_id] = order_counts.get(order_id, 0) + 1
        count = order_counts[order_id]
        # Check if this order_id appears more than once in the dataset
        total_occurrences = (df["order_id"] == order_id).sum()
        if total_occurrences > 1:
            x_labels.append(f"{order_id} ({count})")
        else:
            x_labels.append(order_id)
    
    # Prepare colors based on delivery_outlier_flag
    colors = []
    for flag in df["delivery_outlier_flag"]:
        if flag == True:
            colors.append("crimson")
        else:
            colors.append("steelblue")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    x_pos = range(len(df))
    bars = ax.bar(x_pos, df["delivery_mins"], color=colors)
    ax.set_title("Delivery Time Audit (All Orders)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Order ID", fontsize=12)
    ax.set_ylabel("Delivery Time (minutes)", fontsize=12)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(x_labels, rotation=45, ha="right", fontsize=9)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    # Add threshold line
    ax.axhline(y=180, color="red", linestyle="--", linewidth=1.5, label="Outlier Threshold (180 mins)")
    # Add value labels above bars
    for i, (bar, val) in enumerate(zip(bars, df["delivery_mins"])):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{val:.0f}', ha='center', va='bottom', fontsize=8)
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='steelblue', label='Normal Delivery'),
        Patch(facecolor='crimson', label='Delivery Outlier'),
        plt.Line2D([0], [0], color='red', linestyle='--', label='Outlier Threshold (180 mins)')
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=10)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "delivery_time_audit.png")
    plt.savefig(chart_path, dpi=150)
    plt.close()
    saved_files.append(chart_path)
    
    # Chart d) Payment Status Counts (highlighting invalid statuses)
    status_counts = df["payment_status"].value_counts()
    colors = []
    for status in status_counts.index:
        if pd.isna(status) or str(status).strip() not in VALID_PAYMENT_STATUSES:
            colors.append("orange")
        else:
            colors.append("teal")
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(status_counts.index.astype(str), status_counts.values, color=colors)
    ax.set_title("Payment Status Distribution", fontsize=14, fontweight="bold")
    ax.set_xlabel("Payment Status", fontsize=12)
    ax.set_ylabel("Count", fontsize=12)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    # Add count labels above bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom', fontsize=10)
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='teal', label='Valid Status'),
        Patch(facecolor='orange', label='Invalid / Corrupted Status')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "payment_status_counts.png")
    plt.savefig(chart_path, dpi=150)
    plt.close()
    saved_files.append(chart_path)
    
    return saved_files


def main() -> None:
    df = load_data(DATA_PATH)
    print_overview(df)
    print_breakdowns(df)
    print_anomaly_audit(df)
    
    # Generate charts
    saved_charts = generate_charts(df)
    
    print("\n" + "=" * 60)
    print("CHARTS GENERATED")
    print("=" * 60)
    for chart_path in saved_charts:
        print(f"  {chart_path}")


if __name__ == "__main__":
    main()