import unittest
import os
import statistics
import csv
from unittest.mock import patch, mock_open
from models import Student, Person # Import Person as well
from grade_calculator import GradeCalculator
from report_generator import ReportGenerator # Import ReportGenerator for class comparison test

class TestPerson(unittest.TestCase):
    """
    Unit tests for the base Person class.
    """
    def test_person_initialization(self):
        person = Person("John Doe")
        self.assertEqual(person.name, "John Doe")

    def test_person_display_info(self):
        person = Person("Jane Smith")
        self.assertEqual(person.display_info(), "Name: Jane Smith")

class TestStudent(unittest.TestCase):
    """
    Unit tests for the Student class, including multi-year data, GPA,
    average, weak subjects, and recommendations.
    """
    def setUp(self):
        # Example multi-year scores for a student
        self.multi_year_scores = {
            "100L": {"Math": 80, "English": 75, "Biology": 60},
            "200L": {"Math": 85, "English": 78, "Biology": 65},
            "300L": {"Math": 70, "English": 60, "Biology": 50}
        }
        self.student = Student("Test Student", self.multi_year_scores)

        # Student with no scores
        self.student_no_scores = Student("No Scores", {})

        # Student with some weak scores
        self.student_weak = Student("Weak Student", {
            "100L": {"Math": 45, "English": 62, "Chemistry": 35}
        })

    def test_gpa_calculation_latest_period(self):
        # GPA for 300L: Math(70->5), English(60->4), Biology(50->3) = (5+4+3)/3 = 4.0
        expected_gpa = round((5 + 4 + 3) / 3, 2)
        self.assertEqual(self.student.gpa, expected_gpa)

    def test_average_score_latest_period(self):
        # Average for 300L: (70+60+50)/3 = 60.0
        expected_average = round((70 + 60 + 50) / 3, 2)
        self.assertEqual(self.student.average, expected_average)

    def test_gpa_calculation_specific_period(self):
        # GPA for 100L: Math(80->5), English(75->5), Biology(60->4) = (5+5+4)/3 = 4.67
        gpa_100l = self.student.calculate_gpa(self.multi_year_scores["100L"])
        self.assertEqual(gpa_100l, round((5+5+4)/3, 2))

    def test_average_score_specific_period(self):
        # Average for 200L: (85+78+65)/3 = 76.0
        avg_200l = self.student.calculate_average(self.multi_year_scores["200L"])
        self.assertEqual(avg_200l, round((85+78+65)/3, 2))

    def test_student_no_scores(self):
        self.assertEqual(self.student_no_scores.average, 0.0)
        self.assertEqual(self.student_no_scores.gpa, 0.0)
        self.assertEqual(self.student_no_scores.get_weak_subjects(), [])
        self.assertIn("Excellent performance", self.student_no_scores.get_improvement_recommendations())

    def test_get_weak_subjects(self):
        # Test with default threshold (50.0)
        weak_subjects_default = self.student_weak.get_weak_subjects()
        self.assertIn("Math", weak_subjects_default)
        self.assertIn("Chemistry", weak_subjects_default)
        self.assertNotIn("English", weak_subjects_default) # English (62) is not below 50
        self.assertEqual(len(weak_subjects_default), 2)

    def test_get_weak_subjects_with_custom_threshold(self):
        # Test with custom threshold
        weak_subjects_custom = self.student_weak.get_weak_subjects(threshold=60.0)
        self.assertIn("Math", weak_subjects_custom)
        # Corrected assertion: English (62) is NOT less than 60.0, so it should NOT be in weak subjects.
        self.assertNotIn("English", weak_subjects_custom)
        self.assertIn("Chemistry", weak_subjects_custom)
        self.assertEqual(len(weak_subjects_custom), 2) # Only Math and Chemistry are < 60

    def test_get_weak_subjects_specific_period(self):
        # Test with specific period
        weak_100l = self.student.get_weak_subjects(period="100L", threshold=78)
        self.assertIn("English", weak_100l)
        self.assertIn("Biology", weak_100l)
        self.assertNotIn("Math", weak_100l)

    def test_get_improvement_recommendations(self):
        recommendation_strong = self.student.get_improvement_recommendations()
        self.assertIn("Excellent performance", recommendation_strong)

        recommendation_weak = self.student_weak.get_improvement_recommendations()
        self.assertIn("Areas for improvement: Math, Chemistry", recommendation_weak)
        self.assertIn("Consider focusing extra study time", recommendation_weak)

    def test_get_performance_over_time_average(self):
        expected_avg_progress = {
            "100L": round((80+75+60)/3, 2), # 71.67
            "200L": round((85+78+65)/3, 2), # 76.0
            "300L": round((70+60+50)/3, 2)  # 60.0
        }
        self.assertEqual(self.student.get_performance_over_time(), expected_avg_progress)

    def test_get_performance_over_time_subject(self):
        expected_math_progress = {
            "100L": 80,
            "200L": 85,
            "300L": 70
        }
        self.assertEqual(self.student.get_performance_over_time(subject="Math"), expected_math_progress)
        self.assertEqual(self.student.get_performance_over_time(subject="NonExistent"), {})

    def test_student_display_info(self):
        # This will display info for the latest period (300L)
        expected_gpa = round((5 + 4 + 3) / 3, 2)
        expected_average = round((70 + 60 + 50) / 3, 2)
        expected_info = f"Name: Test Student | GPA (Latest): {expected_gpa:.2f} | Average (Latest): {expected_average:.2f}"
        self.assertEqual(self.student.display_info(), expected_info)


class TestGradeCalculator(unittest.TestCase):
    """
    Unit tests for the GradeCalculator class, focusing on loading, adding,
    saving, and class-level calculations.
    """
    def setUp(self):
        self.test_csv_content = (
            "Name,Department,Year,Math,English,Biology\n"
            "John Doe,Science,100L,85,70,60\n"
            "John Doe,Science,200L,90,75,65\n"
            "Jane Smith,Arts,100L,70,80,55\n"
            "Jane Smith,Arts,200L,75,85,60\n"
        )
        self.temp_filepath = "temp_test_students.csv"
        with open(self.temp_filepath, 'w', newline='') as f:
            f.write(self.test_csv_content)

        self.calculator = GradeCalculator(self.temp_filepath, department_name="TestDept")

    def tearDown(self):
        if os.path.exists(self.temp_filepath):
            os.remove(self.temp_filepath)

    def test_load_students(self):
        self.calculator.load_students()
        self.assertEqual(len(self.calculator.students), 2)
        
        john = self.calculator._students_by_name.get("John Doe")
        jane = self.calculator._students_by_name.get("Jane Smith")

        self.assertIsNotNone(john)
        self.assertIsNotNone(jane)

        self.assertEqual(john.name, "John Doe")
        self.assertEqual(len(john.all_scores), 2) # 100L and 200L
        self.assertEqual(john.all_scores["100L"]["Math"], 85)
        self.assertEqual(john.all_scores["200L"]["English"], 75)
        self.assertEqual(john.gpa, round((5+5+4)/3, 2)) # John's 200L GPA

        self.assertEqual(jane.name, "Jane Smith")
        self.assertEqual(len(jane.all_scores), 2) # 100L and 200L
        self.assertEqual(jane.all_scores["100L"]["Biology"], 55)
        self.assertEqual(jane.all_scores["200L"]["Math"], 75)
        self.assertEqual(jane.gpa, round((5+5+4)/3, 2)) # Jane's 200L GPA

    def test_load_students_file_not_found(self):
        calc = GradeCalculator("non_existent_file.csv")
        with self.assertRaises(FileNotFoundError):
            calc.load_students()

    @patch('builtins.print')
    def test_load_students_no_valid_data(self, mock_print):
        # Simulate a CSV with headers but no data rows, which won't print a warning from load_students
        # Or, simulate a CSV with missing essential headers to trigger a warning from load_students
        empty_content_missing_header = "Name,Year,Math\n" # Missing 'Department' header
        with open(self.temp_filepath, 'w', newline='') as f:
            f.write(empty_content_missing_header)
        
        self.calculator.load_students()
        self.assertEqual(len(self.calculator.students), 0)
        # Now, assert that the specific warning for missing headers was called
        mock_print.assert_called_with(f"Warning: CSV file '{self.temp_filepath}' is missing one or more required columns ('Name', 'Department', 'Year'). Skipping file.")


    def test_add_student_record_new_student(self):
        self.calculator.load_students() # Load initial data
        initial_student_count = len(self.calculator.students)
        
        self.calculator.add_student_record("New Student", "100L", {"Physics": 90, "Chemistry": 88})
        self.assertEqual(len(self.calculator.students), initial_student_count + 1)
        new_student = self.calculator._students_by_name.get("New Student")
        self.assertIsNotNone(new_student)
        self.assertEqual(new_student.all_scores["100L"]["Physics"], 90)
        self.assertEqual(new_student.gpa, round((5+5)/2, 2))

    def test_add_student_record_update_existing_student_new_year(self):
        self.calculator.load_students()
        
        self.calculator.add_student_record("John Doe", "300L", {"Math": 95, "English": 90, "Biology": 88})
        john = self.calculator._students_by_name.get("John Doe")
        self.assertEqual(len(john.all_scores), 3) # Should now have 100L, 200L, 300L
        self.assertEqual(john.all_scores["300L"]["Math"], 95)
        # Check if GPA/average updated to 300L scores
        self.assertEqual(john.gpa, round((5+5+5)/3, 2))

    def test_add_student_record_update_existing_student_same_year(self):
        self.calculator.load_students()
        
        self.calculator.add_student_record("John Doe", "100L", {"Math": 99, "English": 98, "Physics": 97}) # Update 100L
        john = self.calculator._students_by_name.get("John Doe")
        self.assertEqual(len(john.all_scores), 2) # Still 2 years, but 100L updated
        self.assertEqual(john.all_scores["100L"]["Math"], 99)
        self.assertEqual(john.all_scores["100L"]["Physics"], 97) # New subject added to 100L scores

    def test_add_student_record_invalid_score_type(self):
        self.calculator.load_students()
        initial_student_count = len(self.calculator.students)
        
        with patch('builtins.print') as mock_print:
            self.calculator.add_student_record("Bad Score Student", "100L", {"Math": "ninety"})
            self.assertEqual(len(self.calculator.students), initial_student_count) # No new student added
            mock_print.assert_called_with("Error: Invalid score type for Math. Scores must be numbers. Record not added.")

    @patch('builtins.input', side_effect=['new_save_file.csv'])
    def test_save_students_new_file(self, mock_input):
        # Create a calculator with no initial filepath for this test
        calc_manual = GradeCalculator(filepath=None, department_name="ManualDept")
        calc_manual.add_student_record("Manual Student", "100L", {"Art": 70.0, "Music": 80.0}) # Use floats for scores
        calc_manual.add_student_record("Manual Student", "200L", {"Art": 75.0, "Music": 85.0})

        save_filepath = "new_save_file.csv"
        if os.path.exists(save_filepath):
            os.remove(save_filepath)

        calc_manual.save_students()
        self.assertTrue(os.path.exists(save_filepath))

        # Verify content
        with open(save_filepath, 'r', newline='') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            self.assertIn("Name", headers)
            self.assertIn("Department", headers)
            self.assertIn("Year", headers)
            self.assertIn("Art", headers)
            self.assertIn("Music", headers)

            rows = list(reader)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["Name"], "Manual Student")
            self.assertEqual(rows[0]["Year"], "100L")
            self.assertEqual(rows[0]["Art"], "70.0") # Expect "70.0" now
            self.assertEqual(rows[0]["Department"], "ManualDept")

            self.assertEqual(rows[1]["Name"], "Manual Student")
            self.assertEqual(rows[1]["Year"], "200L")
            self.assertEqual(rows[1]["Music"], "85.0") # Expect "85.0" now

        os.remove(save_filepath) # Clean up

    def test_save_students_existing_file(self):
        self.calculator.load_students() # Load initial data
        self.calculator.add_student_record("John Doe", "300L", {"Math": 95, "English": 90}) # Add new year
        self.calculator.add_student_record("New Guy", "100L", {"Science": 80}) # Add new student

        self.calculator.save_students() # Save to temp_test_students.csv

        # Reload the file into a new calculator to verify
        reloaded_calc = GradeCalculator(self.temp_filepath, department_name="ReTestDept")
        reloaded_calc.load_students()

        self.assertEqual(len(reloaded_calc.students), 3) # John, Jane, New Guy
        john = reloaded_calc._students_by_name.get("John Doe")
        new_guy = reloaded_calc._students_by_name.get("New Guy")

        self.assertIsNotNone(john)
        self.assertIsNotNone(new_guy)
        self.assertEqual(len(john.all_scores), 3) # Should have 100L, 200L, 300L
        self.assertEqual(john.all_scores["300L"]["Math"], 95)
        self.assertEqual(new_guy.all_scores["100L"]["Science"], 80)


    def test_class_average(self):
        self.calculator.load_students()
        # John (200L avg): (90+75+65)/3 = 76.666... -> 76.67
        # Jane (200L avg): (75+85+60)/3 = 73.333... -> 73.33
        # Class Avg = (76.67 + 73.33) / 2 = 75.0
        john_latest_avg = round((90+75+65)/3, 2)
        jane_latest_avg = round((75+85+60)/3, 2)
        expected_class_avg = round(statistics.mean([john_latest_avg, jane_latest_avg]), 2)
        self.assertEqual(self.calculator.class_average(), expected_class_avg)

    def test_rank_students(self):
        self.calculator.load_students()
        ranked = self.calculator.rank_students()
        
        # John's 200L GPA: (5+5+4)/3 = 4.67
        # Jane's 200L GPA: (5+5+4)/3 = 4.67
        # In case of tie, original order from loading might be preserved or arbitrary.
        # We'll check if both are present and their GPAs are correct.
        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0].gpa, 4.67)
        self.assertEqual(ranked[1].gpa, 4.67)
        # Can't guarantee order if GPAs are identical, just check presence
        self.assertIn("John Doe", [s.name for s in ranked])
        self.assertIn("Jane Smith", [s.name for s in ranked])


    def test_grade_distribution(self):
        self.calculator.load_students()
        # John (200L): Math 90(A), English 75(A), Biology 65(B) -> 2A, 1B
        # Jane (200L): Math 75(A), English 85(A), Biology 60(B) -> 2A, 1B
        # Total: 4A, 2B
        expected_dist = {'A': 4, 'B': 2, 'C': 0, 'D': 0, 'E': 0, 'F': 0}
        self.assertEqual(self.calculator.grade_distribution(), expected_dist)


class TestReportGenerator(unittest.TestCase):
    """
    Unit tests for the ReportGenerator class, focusing on its display methods
    and the new class comparison feature.
    These tests primarily check if methods run without errors and print expected output.
    """
    def setUp(self):
        self.temp_filepath_physics = "temp_physics.csv"
        self.temp_filepath_cs = "temp_cs.csv"

        self.physics_content = (
            "Name,Department,Year,Physics,Chemistry\n"
            "Alice,Physics,100L,80,75\n"
            "Alice,Physics,200L,85,80\n"
            "Bob,Physics,100L,50,45\n"
            "Bob,Physics,200L,55,50\n"
        )
        self.cs_content = (
            "Name,Department,Year,Programming,Databases\n"
            "Charlie,CS,100L,90,85\n"
            "Charlie,CS,200L,92,88\n"
            "Diana,CS,100L,60,55\n"
            "Diana,CS,200L,65,60\n"
        )

        with open(self.temp_filepath_physics, 'w', newline='') as f:
            f.write(self.physics_content)
        with open(self.temp_filepath_cs, 'w', newline='') as f:
            f.write(self.cs_content)

        self.physics_calc = GradeCalculator(self.temp_filepath_physics, department_name="Physics")
        self.physics_calc.load_students()
        self.cs_calc = GradeCalculator(self.temp_filepath_cs, department_name="Computer Science")
        self.cs_calc.load_students()

        self.report_physics = ReportGenerator(self.physics_calc)
        self.report_cs = ReportGenerator(self.cs_calc)

    def tearDown(self):
        if os.path.exists(self.temp_filepath_physics):
            os.remove(self.temp_filepath_physics)
        if os.path.exists(self.temp_filepath_cs):
            os.remove(self.temp_filepath_cs)

    @patch('builtins.print')
    def test_display_summary(self, mock_print):
        self.report_physics.display_summary()
        mock_print.assert_called() # Just check if print was called, content is complex to assert

    @patch('builtins.print')
    def test_display_top_students(self, mock_print):
        self.report_physics.display_top_students