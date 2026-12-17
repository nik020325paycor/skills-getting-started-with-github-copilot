"""Tests for GET /activities endpoint"""

import pytest


class TestGetActivities:
    """Tests for retrieving all activities"""

    def test_get_activities_returns_200(self, client):
        """
        Test: GET /activities returns 200 OK
        
        AAA Pattern:
        - ARRANGE: (implicit - no setup needed)
        - ACT: Make GET request
        - ASSERT: Verify 200 status code
        """
        # ACT
        response = client.get("/activities")
        
        # ASSERT
        assert response.status_code == 200

    def test_get_activities_returns_dict(self, client):
        """
        Test: Response is a dictionary/object
        
        AAA Pattern:
        - ARRANGE: (implicit)
        - ACT: Make GET request and parse JSON
        - ASSERT: Verify data type is dict
        """
        # ACT
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT
        assert isinstance(data, dict)

    def test_get_activities_contains_all_activities(self, client):
        """
        Test: All 9 activities are present
        
        AAA Pattern:
        - ARRANGE: Define expected activity names
        - ACT: Make GET request
        - ASSERT: Verify all activities exist
        """
        # ARRANGE
        expected_activities = [
            "Chess Club", "Programming Class", "Gym Class",
            "Soccer Team", "Basketball Team", "Art Club",
            "Drama Club", "Science Club", "Debate Team"
        ]
        
        # ACT
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT
        for activity in expected_activities:
            assert activity in data, f"Missing {activity} in response"

    def test_get_activities_has_correct_structure(self, client):
        """
        Test: Each activity has required fields
        
        AAA Pattern:
        - ARRANGE: Define required fields
        - ACT: Make GET request
        - ASSERT: Verify all fields exist
        """
        # ARRANGE
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        # ACT
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT
        for activity_name, activity_data in data.items():
            for field in required_fields:
                assert field in activity_data, f"Missing field '{field}' in {activity_name}"

    def test_get_activities_participants_is_list(self, client):
        """
        Test: Participants field is a list
        
        AAA Pattern:
        - ARRANGE: (implicit)
        - ACT: Get activities
        - ASSERT: Check type is list
        """
        # ACT
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT
        for activity_name, activity_data in data.items():
            assert isinstance(activity_data["participants"], list), \
                f"{activity_name} participants should be a list"

    def test_get_activities_initial_state(self, client):
        """
        Test: Initial state is correct (Chess Club has 2, Soccer Team empty)
        
        AAA Pattern:
        - ARRANGE: (fixture reset_activities sets initial state)
        - ACT: Get activities
        - ASSERT: Verify counts
        """
        # ACT
        response = client.get("/activities")
        data = response.json()
        
        # ASSERT
        assert len(data["Chess Club"]["participants"]) == 2
        assert "michael@mergington.edu" in data["Chess Club"]["participants"]
        assert "daniel@mergington.edu" in data["Chess Club"]["participants"]
        assert len(data["Soccer Team"]["participants"]) == 0
