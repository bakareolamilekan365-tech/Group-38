# models.py

"""
This module defines the core data models for the student performance analysis system.
It includes a base Person class and a Student class that inherits from Person,
demonstrating Object-Oriented Programming (OOP) principles like inheritance and polymorphism.
It now supports tracking learning progress by storing scores for different academic periods.
"""

class Person:
    """
    A base class representing a generic person.
    It encapsulates basic information common to all individuals.
    """
    def __init__(self, name: str):
        """
        Initializes a new Person object.

        Args:
            name (str): The name of the person.
        """
        self.name = name

    def display_info(self):
        """
        Displays basic information about the person.
        This method can be overridden by subclasses to provide more specific details.
        """
        return f"Name: {self.name}"

class Student(Person):
    """
    Represents a student, inheriting from the Person class.
    It extends the Person's attributes with academic scores, now supporting
    scores across multiple academic periods (e.g., years).
    Calculates average score and GPA for a specific period or overall.
    Includes methods to identify weak subjects and generate improvement recommendations,
    and to track learning progress over time.
    """
    def __init__(self, name: str, all_scores: dict):
        """
        Initializes a new Student object.

        Args:
            name (str): The name of the student.
            all_scores (dict): A dictionary where keys are academic periods (e.g., 'Year1', 'Year2')
                               and values are dictionaries of subject scores for that period.
                               Example: {'Year1': {'Math': 80, 'English': 75}, 'Year2': {'Math': 85, 'English': 80}}
        """
        super().__init__(name)
        self.all_scores = all_scores # Stores scores for all academic periods
        # For current calculations, we'll assume the 'current' scores are the latest ones available
        # This will need to be refined if specific year/term analysis is requested
        self.current_period_scores = self._get_latest_scores()
        self.average = self.calculate_average(self.current_period_scores)
        self.gpa = self.calculate_gpa(self.current_period_scores)


    def _get_latest_scores(self) -> dict:
        """
        Helper method to get the scores from the latest academic period.
        Assumes periods are sortable (e.g., 'Year1', 'Year2').
        """
        if not self.all_scores:
            return {}
        # Sort periods to get the latest one
        latest_period = sorted(self.all_scores.keys())[-1]
        return self.all_scores[latest_period]

    def calculate_average(self, scores_for_period: dict) -> float:
        """
        Calculates the average score for a given set of scores (from a specific period).

        Args:
            scores_for_period (dict): A dictionary of subject scores for a specific period.

        Returns:
            float: The rounded average score. Returns 0.0 if no scores are present.
        """
        if not scores_for_period:
            return 0.0
        total = sum(scores_for_period.values())
        return round(total / len(scores_for_period), 2)

    def calculate_gpa(self, scores_for_period: dict) -> float:
        """
        Calculates the Grade Point Average (GPA) for a given set of scores (from a specific period).
        Each score is converted to a grade point using the score_to_point method.

        Args:
            scores_for_period (dict): A dictionary of subject scores for a specific period.

        Returns:
            float: The rounded GPA. Returns 0.0 if no scores are present.
        """
        if not scores_for_period:
            return 0.0
        total_points = sum(self.score_to_point(score) for score in scores_for_period.values())
        return round(total_points / len(scores_for_period), 2)

    def score_to_point(self, score: float) -> float:
        """
        Converts a numerical score into a GPA point value based on a predefined scale.

        Args:
            score (float): The numerical score in a subject.

        Returns:
            float: The corresponding GPA point.
        """
        if score >= 70: return 5.0
        elif score >= 60: return 4.0
        elif score >= 50: return 3.0
        elif score >= 45: return 2.0
        elif score >= 40: return 1.0
        else: return 0.0

    def get_weak_subjects(self, period: str = None, threshold: float = 50.0) -> list[str]:
        """
        Identifies subjects where the student's score falls below a given threshold
        for a specific academic period. If no period is specified, uses the latest scores.

        Args:
            period (str, optional): The academic period (e.g., 'Year1'). If None, uses latest scores.
            threshold (float): The score threshold below which a subject is considered weak.
                               Defaults to 50.0.

        Returns:
            list[str]: A list of subject names where the student performed below the threshold.
                       Returns an empty list if no weak subjects or no scores for the period.
        """
        scores_to_check = self.all_scores.get(period) if period else self.current_period_scores
        if not scores_to_check:
            return []

        weak_subjects = []
        for subject, score in scores_to_check.items():
            if score < threshold:
                weak_subjects.append(subject)
        return weak_subjects

    def get_improvement_recommendations(self, period: str = None) -> str:
        """
        Generates general recommendations for improvement based on weak subjects
        for a specific academic period. If no period is specified, uses the latest scores.

        Args:
            period (str, optional): The academic period (e.g., 'Year1'). If None, uses latest scores.

        Returns:
            str: A formatted string containing recommendations, or a message
                 if no specific weaknesses are identified.
        """
        weak_subjects = self.get_weak_subjects(period=period)
        if not weak_subjects:
            return "Excellent performance! Keep up the great work across all subjects."
        else:
            recommendations = "Areas for improvement: " + ", ".join(weak_subjects) + ".\n"
            recommendations += "Consider focusing extra study time or seeking additional help in these subjects."
            return recommendations

    def get_performance_over_time(self, subject: str = None) -> dict:
        """
        Retrieves a student's performance (average or specific subject score)
        across all recorded academic periods.

        Args:
            subject (str, optional): If provided, returns scores for this specific subject
                                     across periods. If None, returns average scores per period.

        Returns:
            dict: A dictionary where keys are academic periods and values are
                  either the average score or the specific subject score for that period.
        """
        performance_data = {}
        for period, scores in sorted(self.all_scores.items()): # Sort by period for chronological order
            if subject:
                if subject in scores:
                    performance_data[period] = scores[subject]
            else:
                performance_data[period] = self.calculate_average(scores)
        return performance_data

    def display_info(self):
        """
        Overrides the display_info method from the Person class to provide
        student-specific information including GPA and average score for the latest period.

        Returns:
            str: A formatted string with student's name, GPA, and average score.
        """
        return f"Name: {self.name} | GPA (Latest): {self.gpa:.2f} | Average (Latest): {self.average:.2f}"

