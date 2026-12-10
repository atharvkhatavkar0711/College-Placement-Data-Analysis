"""
College Placement Data Analysis
Console-based MCA Mini Project
Technologies: Python 3, Pandas, Matplotlib, CSV
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
pd.set_option('display.width', 200)
pd.set_option('display.max_columns', 10)
pd.set_option('display.max_colwidth', 20)

CSV_FILE = "new_placement_data.csv"

REQUIRED_COLUMNS = [
    "Student_ID", "Student_Name", "Department", "CGPA",
    "Skills", "Placement_Status", "Company", "Package_LPA"
]


def load_data():
    """Load and validate the CSV file."""
    try:
        df = pd.read_csv(CSV_FILE)
    except FileNotFoundError:
        print(f"\nError: {CSV_FILE} was not found.")
        return None
    
    except Exception as error:
        print("\nUnable to read CSV file:", error)
        return None

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        print("\nCSV file is missing these columns:", ", ".join(missing_columns))
        print("Please use the sample CSV structure.")
        return None

    # Clean text columns and convert numeric columns.
    for col in ["Student_ID", "Student_Name", "Department", "Skills",
                "Placement_Status", "Company"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    df["CGPA"] = pd.to_numeric(df["CGPA"], errors="coerce")
    df["Package_LPA"] = pd.to_numeric(df["Package_LPA"], errors="coerce")

    # Standardize placement status.
    df["Placement_Status"] = df["Placement_Status"].str.title()
    valid_status = ["Placed", "Not Placed"]
    invalid_status = ~df["Placement_Status"].isin(valid_status)
    df.loc[invalid_status, "Placement_Status"] = "Not Placed"

    # Fill missing package values with zero.
    df["Package_LPA"] = df["Package_LPA"].fillna(0)

    # Remove records without essential student details.
    df = df[
        (df["Student_ID"] != "") &
        (df["Student_Name"] != "") &
        (df["Department"] != "")
    ].copy()

    # A student marked Not Placed should not have a company/package.
    not_placed = df["Placement_Status"] == "Not Placed"
    df.loc[not_placed, ["Company"]] = ""
    df.loc[not_placed, ["Package_LPA"]] = 0

    return df


def display_students(df):
    print("\n--- ALL STUDENT RECORDS ---")
    if df.empty:
        print("No records found.")
    else:
        print(df.to_string(index=False))


def search_student(df):
    search_value = input("\nEnter Student ID or Student Name: ").strip()
    result = df[
        df["Student_ID"].str.contains(search_value, case=False, na=False) |
        df["Student_Name"].str.contains(search_value, case=False, na=False)
    ]
    print("\n--- SEARCH RESULT ---")
    if result.empty:
        print("No matching student found.")
    else:
        print(result.to_string(index=False))


def placement_statistics(df):
    total = len(df)
    placed = (df["Placement_Status"] == "Placed").sum()
    not_placed = total - placed
    percentage = (placed / total * 100) if total > 0 else 0

    print("\n--- OVERALL PLACEMENT STATISTICS ---")
    print("Total Students       :", total)
    print("Placed Students      :", placed)
    print("Not Placed Students  :", not_placed)
    print(f"Placement Percentage: {percentage:.2f}%")

    placed_df = df[df["Placement_Status"] == "Placed"]
    if not placed_df.empty:
        print(f"Average Package      : {placed_df['Package_LPA'].mean():.2f} LPA")
        print(f"Highest Package      : {placed_df['Package_LPA'].max():.2f} LPA")
        print(f"Lowest Package       : {placed_df['Package_LPA'].min():.2f} LPA")
    else:
        print("No placed-student package data available.")


def department_analysis(df):
    print("\n--- DEPARTMENT-WISE PLACEMENT ANALYSIS ---")
    if df.empty:
        print("No records available.")
        return

    summary = df.groupby("Department").agg(
        Total_Students=("Student_ID", "count"),
        Placed_Students=("Placement_Status", lambda x: (x == "Placed").sum())
    )
    summary["Not_Placed_Students"] = (
        summary["Total_Students"] - summary["Placed_Students"]
    )
    summary["Placement_Percentage"] = (
        summary["Placed_Students"] / summary["Total_Students"] * 100
    )
    print(summary.round(2).to_string())


def company_analysis(df):
    print("\n--- COMPANY-WISE RECRUITMENT ANALYSIS ---")
    placed_df = df[df["Placement_Status"] == "Placed"]
    if placed_df.empty:
        print("No placed-student records available.")
        return

    company_summary = placed_df.groupby("Company").agg(
        Students_Selected=("Student_ID", "count"),
        Average_Package=("Package_LPA", "mean"),
        Highest_Package=("Package_LPA", "max")
    ).sort_values("Students_Selected", ascending=False)

    print(company_summary.round(2).to_string())


def academic_analysis(df):
    print("\n--- ACADEMIC PERFORMANCE ANALYSIS ---")
    valid_cgpa = df.dropna(subset=["CGPA"])
    if valid_cgpa.empty:
        print("No valid CGPA data available.")
        return

    print(f"Average CGPA: {valid_cgpa['CGPA'].mean():.2f}")
    print(f"Highest CGPA: {valid_cgpa['CGPA'].max():.2f}")
    print(f"Lowest CGPA : {valid_cgpa['CGPA'].min():.2f}")

    print("\nPlacement status by department and CGPA:")
    print(
        valid_cgpa.groupby(["Department", "Placement_Status"])["CGPA"]
        .mean().round(2).to_string()
    )


def skills_analysis(df):
    print("\n--- COMMON SKILLS AMONG PLACED STUDENTS ---")
    placed_df = df[df["Placement_Status"] == "Placed"]
    skill_counts = {}

    for skill_list in placed_df["Skills"].dropna():
        for skill in str(skill_list).split(","):
            skill = skill.strip()
            if skill:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1

    if not skill_counts:
        print("No skills data available.")
        return

    for skill, count in sorted(skill_counts.items(), key=lambda item: item[1], reverse=True):
        print(f"{skill}: {count} student(s)")


def show_charts(df):
    placed_count = (df["Placement_Status"] == "Placed").sum()
    not_placed_count = len(df) - placed_count

    # Chart 1: Placed vs Not Placed students.
    plt.figure(figsize=(6, 5))
    plt.bar(["Placed", "Not Placed"], [placed_count, not_placed_count])
    plt.title("Placement Status")
    plt.xlabel("Status")
    plt.ylabel("Number of Students")
    plt.tight_layout()
    plt.show()

    # Chart 2: Department-wise placement percentage.
    dept_total = df.groupby("Department")["Student_ID"].count()
    dept_placed = df[df["Placement_Status"] == "Placed"].groupby("Department")["Student_ID"].count()
    dept_percentage = (dept_placed / dept_total * 100).fillna(0)

    plt.figure(figsize=(8, 5))
    dept_percentage.plot(kind="bar")
    plt.title("Department-wise Placement Percentage")
    plt.xlabel("Department")
    plt.ylabel("Placement Percentage (%)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()

    # Chart 3: Company-wise number of selected students.
    placed_df = df[df["Placement_Status"] == "Placed"]
    if not placed_df.empty:
        company_counts = placed_df["Company"].replace("", "Not Specified").value_counts()
        plt.figure(figsize=(8, 5))
        company_counts.plot(kind="bar")
        plt.title("Company-wise Student Selection")
        plt.xlabel("Company")
        plt.ylabel("Number of Students")
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.show()


def generate_report(df):
    print("\n========== COLLEGE PLACEMENT REPORT ==========")
    placement_statistics(df)
    department_analysis(df)
    company_analysis(df)
    print("==============================================")

    report_name = "placement_summary_report.txt"
    total = len(df)
    placed = (df["Placement_Status"] == "Placed").sum()
    percentage = (placed / total * 100) if total else 0
    placed_df = df[df["Placement_Status"] == "Placed"]

    with open(report_name, "w", encoding="utf-8") as file:
        file.write("COLLEGE PLACEMENT SUMMARY REPORT\n")
        file.write("--------------------------------\n")
        file.write(f"Total Students: {total}\n")
        file.write(f"Placed Students: {placed}\n")
        file.write(f"Not Placed Students: {total - placed}\n")
        file.write(f"Placement Percentage: {percentage:.2f}%\n")
        if not placed_df.empty:
            file.write(f"Average Package: {placed_df['Package_LPA'].mean():.2f} LPA\n")
            file.write(f"Highest Package: {placed_df['Package_LPA'].max():.2f} LPA\n")

    print(f"\nSummary report saved as '{report_name}'.")


def main():
    
    df = load_data()

    if df is None:
        print("Project could not start. Please check the CSV file.")
        return

    while True:
        print("\n========== COLLEGE PLACEMENT DATA ANALYSIS ==========")
        print("1. Display All Student Records")
        print("2. Search Student by ID or Name")
        print("3. Overall Placement Statistics")
        print("4. Department-wise Analysis")
        print("5. Company-wise Analysis")
        print("6. Academic Performance Analysis")
        print("7. Skills Analysis")
        print("8. Display Charts")
        print("9. Generate Summary Report")
        print("10. Reload CSV Data")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            display_students(df)
        elif choice == "2":
            search_student(df)
        elif choice == "3":
            placement_statistics(df)
        elif choice == "4":
            department_analysis(df)
        elif choice == "5":
            company_analysis(df)
        elif choice == "6":
            academic_analysis(df)
        elif choice == "7":
            skills_analysis(df)
        elif choice == "8":
            show_charts(df)
        elif choice == "9":
            generate_report(df)
        elif choice == "10":
            new_df = load_data()
            if new_df is not None:
                df = new_df
                print("CSV data reloaded successfully.")
        elif choice == "0":
            print("\nThank you for using College Placement Data Analysis System.")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 10.")


if __name__ == "__main__":
    main()
