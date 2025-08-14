# grade_calculator.py

import csv
import os
import statistics
from collections import defaultdict # Used for easier aggregation of student scores
from models import Student # Import the Student class from our models module

"""
This module contains the GradeCalculator class, responsible for loading student data
from CSV files, now supporting multiple academic years/periods per student.
It also includes a new method to manually add or update student records in memory,
and a method to save the current student data back to a CSV file.
It performs class-level calculations (like average score), and ranks students
based on their GPA for the latest period. It handles file operations and
integrates with the Student model for learning progress tracking.
"""

class GradeCalculator:
    """
    Manages the loading, calculation, and ranking of student data,
    now capable of handling scores across multiple academic periods and
    allowing manual addition/update of student records, and saving to file.
    It acts as a central point for aggregating and analyzing student performance.
    """
    def __init__(self, filepath: str = None, department_name: str = "Unknown"): # Added department_name
        """
        Initializes the GradeCalculator.

        Args:
            filepath (str, optional): The path to the CSV file containing student names,
                                      academic periods, and scores. Can be None if
                                      this calculator is primarily for manual data entry.
            department_name (str): The name of the department/class this calculator represents.
                                   Used for saving data back to CSV.
        """
        self.filepath = filepath
        self.students = [] # A list to store Student objects
        # Internal mapping for quick lookup of students by name
        self._students_by_name = {}
        self.department_name = department_name # Store department name for saving

    def load_students(self):
        """
        Loads student data from the specified CSV file, now supporting multiple
        academic periods per student. It aggregates scores for each student
        across different years/periods before creating Student objects.
        Includes robust error handling for file not found and invalid data within the CSV.

        Raises:
            FileNotFoundError: If the specified CSV file does not exist.
            ValueError: If a score cannot be converted to a float.
        """
        if not self.filepath:
            print("No filepath provided for loading students. Skipping file load.")
            return

        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"Error: File not found at '{self.filepath}'. "
                                    f"Please ensure the CSV file exists and the path is correct.")

        # Use a defaultdict to aggregate scores for each student across different years
        # Structure: {'Student Name': {'Year': {'Subject': score, ...}, 'Department': 'DeptName'}}
        students_raw_data = defaultdict(lambda: {'periods': defaultdict(dict), 'department': self.department_name})
        invalid_rows_count = 0
        expected_headers = ["Name", "Department", "Year"]

        try:
            with open(self.filepath, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                # Validate essential headers
                if not all(header in reader.fieldnames for header in expected_headers):
                    print(f"Warning: CSV file '{self.filepath}' is missing one or more required columns "
                          f"('Name', 'Department', 'Year'). Skipping file.")
                    return

                for row_num, row in enumerate(reader, start=2):
                    name = row.get("Name")
                    year = row.get("Year")
                    department_in_csv = row.get("Department")

                    if not name or name.strip() == "":
                        print(f"Warning: Skipping row {row_num} due to missing or empty student name: {row}")
                        invalid_rows_count += 1
                        continue
                    if not year or year.strip() == "":
                        print(f"Warning: Skipping row {row_num} for student '{name}' due to missing or empty academic year.")
                        invalid_rows_count += 1
                        continue
                    
                    # Update department name if present in CSV, otherwise use the one from init
                    if department_in_csv and department_in_csv.strip():
                        students_raw_data[name]['department'] = department_in_csv.strip()

                    current_period_scores = {}
                    has_valid_scores = False
                    for subject_header, score_str in row.items():
                        if subject_header in expected_headers:
                            continue
                        try:
                            score = float(score_str)
                            current_period_scores[subject_header] = score
                            has_valid_scores = True
                        except (ValueError, TypeError):
                            print(f"Warning: Invalid score '{score_str}' for '{subject_header}' for student '{name}' in year '{year}' (row {row_num}). This subject's score will be ignored for this period.")

                    if not has_valid_scores:
                        print(f"Warning: Student '{name}' in year '{year}' (row {row_num}) has no valid scores. This period's data will be skipped for this student.")
                        invalid_rows_count += 1
                        continue

                    students_raw_data[name]['periods'][year] = current_period_scores

            # Now, create/update Student objects from the aggregated data
            # We need to preserve existing students if this is a subsequent load
            # or if manual data was added.
            for name, data_for_student in students_raw_data.items():
                all_scores_for_student = data_for_student['periods']
                
                if all_scores_for_student: # Ensure there's at least one year of data
                    # If student already exists, update their all_scores
                    if name in self._students_by_name:
                        existing_student = self._students_by_name[name]
                        # Merge new periods with existing ones, new periods overwrite old ones
                        for year, scores in all_scores_for_student.items():
                            existing_student.all_scores[year] = scores
                        # Re-calculate current period average/gpa based on potentially new latest scores
                        existing_student.current_period_scores = existing_student._get_latest_scores()
                        existing_student.average = existing_student.calculate_average(existing_student.current_period_scores)
                        existing_student.gpa = existing_student.calculate_gpa(existing_student.current_period_scores)
                    else:
                        # Create new student if not existing
                        student = Student(name, all_scores_for_student)
                        self.students.append(student)
                        self._students_by_name[name] = student
                else:
                    print(f"Warning: No valid score data found for student '{name}'. Skipping.")
                    invalid_rows_count += 1


            if invalid_rows_count > 0:
                print(f"\nFinished loading. Encountered {invalid_rows_count} row(s)/student(s) with issues.")

        except Exception as e:
            print(f"An unexpected error occurred while reading the CSV file: {e}")
            raise

    def add_student_record(self, name: str, year: str, scores: dict):
        """
        Manually adds a new academic record for a student or updates an existing one.
        If the student does not exist, a new Student object is created.
        If the student exists, their scores for the specified year are updated/added.

        Args:
            name (str): The name of the student.
            year (str): The academic period (e.g., '100L', '200L').
            scores (dict): A dictionary of subject scores for the given year.
        """
        if not name or not year or not scores:
            print("Error: Student name, academic year, and scores cannot be empty.")
            return

        # Validate scores
        for subject, score in scores.items():
            if not isinstance(score, (int, float)):
                print(f"Error: Invalid score type for {subject}. Scores must be numbers. Record not added.")
                return
            if not (0 <= score <= 100):
                print(f"Error: Score for {subject} ({score}) must be between 0 and 100. Record not added.")
                return

        student_found = self._students_by_name.get(name)

        if student_found:
            # Student exists, update their scores for the specific year
            student_found.all_scores[year] = scores
            # Re-calculate current period average/gpa if this is the latest year
            student_found.current_period_scores = student_found._get_latest_scores()
            student_found.average = student_found.calculate_average(student_found.current_period_scores)
            student_found.gpa = student_found.calculate_gpa(student_found.current_period_scores)
            print(f"Updated record for '{name}' for year '{year}'.")
        else:
            # Student does not exist, create a new one
            all_scores_for_new_student = {year: scores}
            new_student = Student(name, all_scores_for_new_student)
            self.students.append(new_student)
            self._students_by_name[name] = new_student
            print(f"Added new student '{name}' with data for year '{year}'.")

    def save_students(self):
        """
        Saves the current in-memory student data for this class back to its
        associated CSV file. If no filepath is set, it prompts the user for one.
        This method reconstructs the flat CSV format from the nested student data.
        """
        if not self.filepath:
            print("No file path associated with this class. Please enter a filename to save to.")
            new_filepath = input("Enter filename (e.g., my_new_class.csv): ").strip()
            if not new_filepath:
                print("Save cancelled: No filename provided.")
                return
            if not new_filepath.lower().endswith('.csv'):
                new_filepath += '.csv'
            self.filepath = new_filepath
            print(f"Saving to new file: '{self.filepath}'")

        if not self.students:
            print("No student data to save.")
            return

        # Collect all unique subject headers across all students and all periods
        all_subjects = set()
        for student in self.students:
            for period_scores in student.all_scores.values():
                all_subjects.update(period_scores.keys())
        
        # Define the fixed headers
        fixed_headers = ["Name", "Department", "Year"]
        # Sort subjects alphabetically for consistent header order
        dynamic_headers = sorted(list(all_subjects))
        
        # Combine all headers
        fieldnames = fixed_headers + dynamic_headers

        try:
            with open(self.filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for student in self.students:
                    # Sort periods to ensure consistent order in CSV
                    for year in sorted(student.all_scores.keys()):
                        row_data = {
                            "Name": student.name,
                            "Department": self.department_name, # Use the department name from GradeCalculator
                            "Year": year
                        }
                        # Add subject scores for the current year
                        for subject, score in student.all_scores[year].items():
                            row_data[subject] = score
                        
                        writer.writerow(row_data)
            print(f"Successfully saved data for '{self.department_name}' to '{self.filepath}'.")
        except Exception as e:
            print(f"Error saving data to '{self.filepath}': {e}")


    def class_average(self) -> float:
        """
        Calculates the average score for all students in the class, based on their
        latest academic period's average score.

        Returns:
            float: The rounded class average score. Returns 0.0 if no students are loaded.
        """
        if not self.students:
            return 0.0
        return round(statistics.mean([s.average for s in self.students]), 2)

    def rank_students(self) -> list[Student]:
        """
        Ranks students based on their GPA from their latest academic period in descending order.

        Returns:
            list[Student]: A sorted list of Student objects, from highest to lowest GPA.
        """
        return sorted(self.students, key=lambda s: s.gpa, reverse=True)

    def grade_distribution(self) -> dict:
        """
        Calculates the distribution of grades (A, B, C, D, E, F) across all subjects
        of all students, using scores from their latest academic period.

        Returns:
            dict: A dictionary where keys are grade letters and values are the
                  count of subjects that received that grade.
        """
        grade_count = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'F': 0}
        for student in self.students:
            for score in student.current_period_scores.values():
                if score >= 70:
                    grade_count['A'] += 1
                elif score >= 60:
                    grade_count['B'] += 1
                elif score >= 50:
                    grade_count['C'] += 1
                elif score >= 45:
                    grade_count['D'] += 1
                elif score >= 40:
                    grade_count['E'] += 1
                else:
                    grade_count['F'] += 1
        return grade_count

