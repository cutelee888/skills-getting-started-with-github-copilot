"""
Pytest configuration and fixtures for testing the FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset activities to clean state before each test."""
    # Store original activities state
    original_activities = {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        },
        "Soccer Team": {
            "description": "Practice teamwork and compete in soccer matches",
            "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
            "max_participants": 18,
            "participants": []
        },
        "Swimming Club": {
            "description": "Improve swimming skills and endurance",
            "schedule": "Wednesdays, 3:30 PM - 5:00 PM",
            "max_participants": 15,
            "participants": []
        },
        "Drama Club": {
            "description": "Act, direct, and perform in school productions",
            "schedule": "Mondays and Wednesdays, 3:30 PM - 5:00 PM",
            "max_participants": 25,
            "participants": []
        },
        "Art Workshop": {
            "description": "Explore drawing, painting, and mixed media",
            "schedule": "Thursdays, 3:30 PM - 5:00 PM",
            "max_participants": 16,
            "participants": []
        },
        "Science Club": {
            "description": "Conduct experiments and explore scientific concepts",
            "schedule": "Wednesdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": []
        },
        "Debate Team": {
            "description": "Develop public speaking and argumentation skills",
            "schedule": "Tuesdays, 3:30 PM - 5:00 PM",
            "max_participants": 14,
            "participants": []
        }
    }

    # Clear current activities and reset to original state
    activities.clear()
    activities.update(original_activities)
    
    yield
    
    # Cleanup: reset again after test
    activities.clear()
    activities.update(original_activities)


@pytest.fixture
def client():
    """Return a TestClient instance for making requests to the app."""
    return TestClient(app)


@pytest.fixture
def sample_activity():
    """Return a sample activity name that exists in the database."""
    return "Soccer Team"


@pytest.fixture
def sample_email():
    """Return a sample email for testing signup."""
    return "student@mergington.edu"


@pytest.fixture
def existing_email():
    """Return an email of a student already signed up for Chess Club."""
    return "michael@mergington.edu"


@pytest.fixture
def nonexistent_activity():
    """Return a name of an activity that does not exist."""
    return "Nonexistent Club"
