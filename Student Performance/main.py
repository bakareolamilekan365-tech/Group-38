# main.py

from grade_calculator import GradeCalculator
from report_generator import ReportGenerator
import sys # Import sys for exiting the program gracefully
import os  # Import os for listing files

"""
This is the main entry point for the Student Performance Analysis CLI Application.
It handles user interaction, loads student data (now supporting multi-year data),
and generates various academic reports including class summaries, top students,
all student records, individual student learning progress, class comparison,
and now allows for manual addition and saving of student records.
It features improved robustness with a 'back' option, enhanced user guidance,
and the ability to select CSV files by number or create new ones.
"""

# Define a constant for the prompt symbol for consistency
PROMPT_SYMBOL = "> "

def show_menu():
    """
    Displays the main menu options to the user.
    """
    print("\n" + "=" * 35)
    print("  STUDENT PERFORMANCE ANALYZER")
    print("=" * 35)
    print("1. Load Another Class/Department Data")
    print("2. Add/Update Student Record (Current Class)")
    print("3. View Current Class Summary")
    print("4. View Current Class Top Students")
    print("5. View Current Class All Students")
    print("6. View Student Learning Progress (Current Class)")
    print("7. Compare Loaded Classes")
    print("8. Save Current Class Data") # New option for saving
    print("9. Exit") # Updated exit option
    print("=" * 35)

def get_user_input(prompt: str, allow_back: bool = True) -> str | None:
    """
    Helper function to get user input with a consistent prompt symbol and
    an option to go back.

    Args:
        prompt (str): The message to display to the user.
        allow_back (bool): If True, informs the user they can type 'back' to cancel.

    Returns:
        str | None: The user's input string, or None if 'back' was entered.
    """
    if allow_back:
        full_prompt = f"{prompt} (Type 'back' to cancel) {PROMPT_SYMBOL}"
    else:
        full_prompt = f"{prompt} {PROMPT_SYMBOL}"
    
    user_input = input(full_prompt).strip()
    if allow_back and user_input.lower() == 'back':
        return None
    return user_input

def list_csv_files(directory: str = '.') -> list[str]:
    """
    Lists all .csv files in the specified directory.

    Args:
        directory (str): The directory to search in. Defaults to the current directory.

    Returns:
        list[str]: A list of CSV filenames.
    """
    csv_files = [f for f in os.listdir(directory) if f.endswith('.csv') and os.path.isfile(os.path.join(directory, f))]
    return sorted(csv_files) # Sort for consistent numbering

def select_filepath_or_create(dept_name: str) -> str | None:
    """
    Guides the user to select an existing CSV file by number, enter a path,
    create a new empty CSV file, or start with empty data.

    Args:
        dept_name (str): The name of the department/class being loaded, for context.

    Returns:
        str | None: The selected/created file path, an empty string if manual entry
                    is chosen, or None if the user cancels.
    """
    csv_files = list_csv_files()
    
    while True:
        print("\n--- File Selection Options for", dept_name, "---")
        print("1. Select an existing CSV file by number from the list below.")
        print("2. Enter a full path to a CSV file.")
        print("3. Create a new empty CSV file.")
        print("4. Start with empty data (for manual entry).")
        print("---------------------------------------")
        
        if csv_files:
            print("Available CSV files in current directory:")
            for i, file in enumerate(csv_files):
                print(f"  {i+1}. {file}")
        else:
            print("  No CSV files found in current directory.")

        action_choice = get_user_input("Choose an option (1-4)", allow_back=True)

        if action_choice is None: # User typed 'back'
            return None

        if not action_choice.isdigit() or not (1 <= int(action_choice) <= 4):
            print("Invalid option. Please choose a number between 1 and 4.")
            continue

        action_choice = int(action_choice)

        if action_choice == 1: # Select from listed files
            if not csv_files:
                print("No CSV files available to select by number. Please choose another option.")
                continue
            file_num_str = get_user_input("Enter the number of the CSV file to select")
            if file_num_str is None: continue
            if not file_num_str.isdigit():
                print("Invalid input. Please enter a number.")
                continue
            idx = int(file_num_str) - 1
            if 0 <= idx < len(csv_files):
                return csv_files[idx]
            else:
                print("Invalid number. Please select a number from the list.")
                continue

        elif action_choice == 2: # Enter a full path
            filepath = get_user_input("Enter the full path to the CSV file")
            if filepath is None: continue
            if not filepath:
                print("File path cannot be empty. Please try again.")
                continue
            return filepath

        elif action_choice == 3: # Create a new empty CSV file
            new_filename = get_user_input("Enter the name for the new CSV file (e.g., my_new_class.csv)")
            if new_filename is None: continue
            if not new_filename:
                print("Filename cannot be empty. Aborting file creation.")
                continue
            if not new_filename.lower().endswith('.csv'):
                new_filename += '.csv'
            
            try:
                with open(new_filename, 'w', newline='', encoding='utf-8') as f:
                    f.write("Name,Department,Year\n") # Basic headers
                print(f"Successfully created new empty CSV file: '{new_filename}'")
                return new_filename
            except Exception as e:
                print(f"Error creating file '{new_filename}': {e}. Please try again.")
                continue

        elif action_choice == 4: # Start with empty data (manual entry)
            return "" # Empty string signals manual entry


def main():
    """
    The main function that runs the student performance analysis application.
    It prompts the user for CSV files, loads data, and allows the user
    to navigate through different report options, including learning progress,
    class comparison, and manual data entry.
    """
    print("Welcome to the Student Performance Analyzer!")

    loaded_classes = {}
    current_class_name = None

    print("\n--- Initial Class Data Load ---")
    print("You need to load at least one class to start.")
    while not loaded_classes:
        dept_name = get_user_input("Enter a name for this class/department (e.g., Physics, English)", allow_back=False)
        if not dept_name:
            print("Class/Department name cannot be empty. Please try again.")
            continue

        filepath = select_filepath_or_create(dept_name)
        if filepath is None: # User typed 'back' during file selection
            print("Operation cancelled. Please load a class to continue.")
            continue # Stay in loop to prompt for file again

        # If filepath is empty, create a calculator for manual entry
        if not filepath: # This means user chose to start with empty data
            calculator = GradeCalculator(filepath=None, department_name=dept_name) # Pass department_name
            loaded_classes[dept_name] = calculator
            current_class_name = dept_name
            print(f"Initialized '{dept_name}' for manual data entry.")
            break # Exit initial load loop as a class is now 'loaded'
        else: # User provided a file path (either by typing or selecting a number)
            calculator = GradeCalculator(filepath=filepath, department_name=dept_name) # Pass department_name
            try:
                calculator.load_students()
                if not calculator.students:
                    print(f"No valid student records found in '{filepath}'. Please check the file content or try another file.")
                    continue
                else:
                    loaded_classes[dept_name] = calculator
                    current_class_name = dept_name
                    print(f"Successfully loaded '{dept_name}' data.")
            except FileNotFoundError as e:
                print(f"{e}")
                continue
            except Exception as e:
                print(f"An unexpected error occurred during file loading: {e}")
                continue
        break # Break from initial load loop if successful

    # Main application loop
    while True:
        show_menu()
        if current_class_name:
            print(f"Current active class: {current_class_name}")
        else:
            print("Error: No active class selected (this should not happen after initial load).")

        choice = get_user_input("Choose an option", allow_back=False) # Main menu doesn't have 'back'

        current_calculator = loaded_classes.get(current_class_name)
        if current_calculator:
            report = ReportGenerator(current_calculator)
        else:
            print("Error: No current class selected or loaded. Please load a class first (Option 1).")
            continue

        if choice == '1': # Load Another Class/Department Data
            dept_name = get_user_input("Enter a name for this new class/department (e.g., Chemistry, Arts)")
            if dept_name is None: continue # User typed 'back'
            if not dept_name:
                print("Class/Department name cannot be empty. Aborting load.")
                continue
            if dept_name in loaded_classes:
                print(f"Class '{dept_name}' already loaded. Overwriting existing data.")

            filepath = select_filepath_or_create(dept_name)
            if filepath is None: continue # User typed 'back'
            
            if not filepath: # User chose to start with empty data
                new_calculator = GradeCalculator(filepath=None, department_name=dept_name) # Pass department_name
                loaded_classes[dept_name] = new_calculator
                current_class_name = dept_name
                print(f"Initialized '{dept_name}' for manual data entry.")
            else: # User provided a file path (typed or selected by number)
                new_calculator = GradeCalculator(filepath=filepath, department_name=dept_name) # Pass department_name
                try:
                    new_calculator.load_students()
                    if not new_calculator.students:
                        print(f"No valid student records found in '{filepath}'. Data for '{dept_name}' not loaded.")
                    else:
                        loaded_classes[dept_name] = new_calculator
                        current_class_name = dept_name
                        print(f"Successfully loaded and switched to '{dept_name}' data.")
                except FileNotFoundError as e:
                    print(f"{e}. Data for '{dept_name}' not loaded.")
                except Exception as e:
                    print(f"An unexpected error occurred during file loading: {e}. Data for '{dept_name}' not loaded.")

        elif choice == '2': # Add/Update Student Record
            print("\n--- Add/Update Student Record ---")
            student_name = get_user_input("Enter student's full name")
            if student_name is None: continue
            if not student_name:
                print("Student name cannot be empty. Aborting.")
                continue
            
            academic_year = get_user_input("Enter academic year (e.g., 100L, 200L, 300L)")
            if academic_year is None: continue
            if not academic_year:
                print("Academic year cannot be empty. Aborting.")
                continue

            scores = {}
            print("Enter subject scores (e.g., Math:85, English:70). Type 'done' when finished.")
            while True:
                subject_input = get_user_input("Subject:Score (or 'done')", allow_back=False)
                if subject_input.lower() == 'done':
                    break
                
                if ':' in subject_input:
                    try:
                        subject, score_str = subject_input.split(':', 1)
                        score = float(score_str)
                        if not (0 <= score <= 100):
                            print("Score must be between 0 and 100. Please re-enter.")
                            continue
                        scores[subject.strip()] = score
                    except ValueError:
                        print("Invalid score format. Please use 'Subject:Score' (e.g., Math:85).")
                    except Exception as e:
                        print(f"An error occurred: {e}. Please try again.")
                else:
                    print("Invalid format. Please use 'Subject:Score' (e.g., Math:85).")
            
            if not scores:
                print("No valid scores entered. Record not added/updated.")
                continue

            current_calculator.add_student_record(student_name, academic_year, scores)
            print("---------------------------------")


        elif choice == '3': # View Current Class Summary
            report.display_summary()
        elif choice == '4': # View Current Class Top Students
            while True:
                limit_str = get_user_input("Enter number of top students to display (default 5)")
                if limit_str is None:
                    break
                if not limit_str:
                    limit = 5
                else:
                    try:
                        limit = int(limit_str)
                        if limit <= 0:
                            print("Please enter a positive number.")
                            continue
                        break
                    except ValueError:
                        print("Invalid input. Please enter a number.")
            if limit_str is not None:
                report.display_top_students(limit)

        elif choice == '5': # View Current Class All Students
            report.display_all_students()
        elif choice == '6': # View Student Learning Progress (Current Class)
            student_name = get_user_input("Enter the name of the student to view progress")
            if student_name is None: continue
            report.display_student_learning_progress(student_name)
        elif choice == '7': # Compare Loaded Classes
            if len(loaded_classes) < 2:
                print("Please load at least two classes/departments (Option 1) to perform a comparison.")
            else:
                print("\n--- Available Classes for Comparison ---")
                for i, name in enumerate(loaded_classes.keys(), 1):
                    print(f"{i}. {name}")
                print("---------------------------------------")
                ReportGenerator.compare_classes(loaded_classes)

        elif choice == '8': # Save Current Class Data (NEW)
            if current_calculator.filepath is None and not current_calculator.students:
                print("This class was created for manual entry but has no data to save yet.")
                print("Please add some student records (Option 2) before saving.")
            else:
                current_calculator.save_students()

        elif choice == '9': # Exit
            print("Thank you for using the Student Performance Analyzer. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid option. Please choose a number between 1 and 9.")

if __name__ == "__main__":
    main()
