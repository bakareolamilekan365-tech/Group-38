# report_generator.py

import statistics # Import statistics for potential use in comparison
from grade_calculator import GradeCalculator
from models import Student # Import Student to use its methods

"""
This module defines the ReportGenerator class, which is responsible for
generating and displaying various performance reports based on the data
processed by the GradeCalculator. It leverages the OOP design by interacting
with Student and GradeCalculator objects.
Now includes the generation and display of recommendations for student improvement,
the ability to show learning progress over academic periods, and
a new static method for comparing multiple loaded classes.
"""

class ReportGenerator:
    """
    Generates and displays comprehensive reports on student performance,
    class averages, grade distributions, learning progress over time,
    and provides functionality for comparing multiple classes.
    """
    def __init__(self, calculator: GradeCalculator):
        """
        Initializes the ReportGenerator with an instance of GradeCalculator.

        Args:
            calculator (GradeCalculator): An instance of GradeCalculator
                                          containing loaded student data.
        """
        self.calculator = calculator

    def display_summary(self):
        """
        Displays a summary of the class performance, including total students
        and the overall class average score. It also shows the grade distribution
        across all subjects for the latest academic period.
        """
        print("\n" + "=" * 35)
        print("  CLASS PERFORMANCE SUMMARY")
        print("=" * 35)
        total_students = len(self.calculator.students)
        class_avg_score = self.calculator.class_average()

        print(f"Total Students: {total_students}")
        print(f"Class Average Score (Latest Period): {class_avg_score:.2f}\n") # Clarify "Latest Period"

        print("GRADE DISTRIBUTION (across all subjects for latest period):")
        distribution = self.calculator.grade_distribution()
        # Ensure consistent order for display
        ordered_grades = ['A', 'B', 'C', 'D', 'E', 'F']
        for grade in ordered_grades:
            count = distribution.get(grade, 0) # Use .get() to handle cases where a grade might not be present
            print(f"  {grade}: {count} subject(s)")
        print("=" * 35)


    def display_top_students(self, limit: int = 5):
        """
        Displays a list of top students ranked by their GPA from the latest
        academic period, along with personalized improvement recommendations.

        Args:
            limit (int): The maximum number of top students to display. Defaults to 5.
        """
        print(f"\n" + "=" * 35)
        print(f"  TOP {limit} STUDENTS (by GPA - Latest Period)")
        print("=" * 35)
        ranked_students = self.calculator.rank_students()[:limit]

        if not ranked_students:
            print("No students available to rank.")
            print("=" * 35)
            return

        for idx, student in enumerate(ranked_students, 1):
            # Using the polymorphic display_info method from the Student class
            print(f"{idx}. {student.display_info()}")
            # Display improvement recommendations for each student
            recommendation = student.get_improvement_recommendations()
            print(f"   Recommendation: {recommendation}\n")
        print("=" * 35)


    def display_all_students(self):
        """
        Displays records for all students, including their GPA, average score
        (both for the latest period), and personalized improvement recommendations.
        Students are displayed in ranked order (highest GPA first).
        """
        print("\n" + "=" * 35)
        print("  ALL STUDENT RECORDS")
        print("=" * 35)
        all_students = self.calculator.rank_students() # Get all students, already ranked

        if not all_students:
            print("No student records found.")
            print("=" * 35)
            return

        for student in all_students:
            # Using the polymorphic display_info method from the Student class
            print(student.display_info())
            # Display improvement recommendations for each student
            recommendation = student.get_improvement_recommendations()
            print(f"  Recommendation: {recommendation}\n")
        print("=" * 35)

    def display_student_learning_progress(self, student_name: str):
        """
        Displays the learning progress of a specific student over different academic periods.
        Shows average score progress and scores in individual subjects.

        Args:
            student_name (str): The name of the student whose progress is to be displayed.
        """
        student_found = None
        for student in self.calculator.students:
            if student.name.lower() == student_name.lower():
                student_found = student
                break

        if not student_found:
            print(f"\nError: Student '{student_name}' not found in the current class.")
            return

        print(f"\n" + "=" * 35)
        print(f"  LEARNING PROGRESS FOR {student_found.name.upper()}")
        print("=" * 35)

        # Display overall average score progress
        avg_progress = student_found.get_performance_over_time()
        if avg_progress:
            print("Average Score Progress:")
            for period, avg_score in avg_progress.items():
                print(f"  {period}: {avg_score:.2f}")
        else:
            print("  No average score data available for different periods.")

        print("\nSubject-wise Progress:")
        # Get all unique subjects across all periods for the student
        all_subjects = set()
        for period_scores in student_found.all_scores.values():
            all_subjects.update(period_scores.keys())

        if not all_subjects:
            print("  No subject scores available for different periods.")
        else:
            for subject in sorted(list(all_subjects)): # Sort subjects alphabetically
                subject_progress = student_found.get_performance_over_time(subject=subject)
                if subject_progress:
                    print(f"  {subject}:")
                    for period, score in subject_progress.items():
                        print(f"    {period}: {score:.2f}")
                else:
                    print(f"  {subject}: No data for different periods.")
        print("=" * 35)

    @staticmethod
    def compare_classes(loaded_classes: dict):
        """
        Compares the performance of multiple loaded classes/departments.
        Displays key metrics for each class side-by-side for easy comparison.

        Args:
            loaded_classes (dict): A dictionary where keys are class names (str)
                                   and values are GradeCalculator instances.
        """
        print("\n" + "=" * 50)
        print("  CLASS COMPARISON REPORT")
        print("=" * 50)

        if len(loaded_classes) < 2:
            print("Not enough classes loaded for comparison. Please load at least two.")
            print("=" * 50)
            return

        # Prepare data for comparison
        comparison_data = {}
        for class_name, calculator_instance in loaded_classes.items():
            total_students = len(calculator_instance.students)
            class_avg_score = calculator_instance.class_average()
            # Get grade distribution for the latest period
            grade_dist = calculator_instance.grade_distribution()
            
            comparison_data[class_name] = {
                "Total Students": total_students,
                "Class Average Score (Latest)": class_avg_score,
                "Grade Distribution (Latest)": grade_dist
            }

        # Print comparison header
        header = f"{'Metric':<30}"
        for class_name in comparison_data.keys():
            header += f"{class_name:<20}"
        print(header)
        print("-" * (30 + len(loaded_classes) * 20))

        # Print Total Students
        line = f"{'Total Students':<30}"
        for class_name in comparison_data.keys():
            line += f"{comparison_data[class_name]['Total Students']:<20}"
        print(line)

        # Print Class Average Score
        line = f"{'Class Average Score (Latest)':<30}"
        for class_name in comparison_data.keys():
            line += f"{comparison_data[class_name]['Class Average Score (Latest)']:<20.2f}"
        print(line)

        print("\nGrade Distribution (Latest Period):")
        ordered_grades = ['A', 'B', 'C', 'D', 'E', 'F']
        for grade in ordered_grades:
            line = f"  {grade} Count:"
            # Pad the grade count line to align with the metric column
            line = f"{line:<30}"
            for class_name in comparison_data.keys():
                count = comparison_data[class_name]['Grade Distribution (Latest)'].get(grade, 0)
                line += f"{count:<20}"
            print(line)

        print("\n" + "=" * 50)

