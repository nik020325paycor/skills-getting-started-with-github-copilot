"""Tests for POST /activities/{activity_name}/signup endpoint"""

import pytest


class TestSignup:
    """Tests for user signup functionality"""

    def test_successful_signup_to_empty_activity(self, client):
        """
        Test: User can sign up to an activity with no participants
        
        AAA Pattern:
        - ARRANGE: Prepare activity name and email
        - ACT: Send POST signup request
        - ASSERT: Verify 200 response and participant added
        """
        # ARRANGE
        activity_name = "Soccer Team"
        email = "john@test.com"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )
        
        # ASSERT
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]

    def test_successful_signup_to_activity_with_participants(self, client):
        """
        Test: User can sign up to activity that already has participants
        
        AAA Pattern:
        - ARRANGE: Choose activity with existing participants
        - ACT: Send POST signup for new participant
        - ASSERT: Verify 200 and participant appears in list
        """
        # ARRANGE
        activity_name = "Chess Club"
        email = "newuser@test.com"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        get_response = client.get("/activities")
        activities = get_response.json()
        
        # ASSERT
        assert response.status_code == 200
        assert email in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == 3

    def test_duplicate_signup_rejected(self, client):
        """
        Test: Cannot sign up twice with same email to same activity
        
        AAA Pattern:
        - ARRANGE: Identify existing participant
        - ACT: Try to signup same email again
        - ASSERT: Verify 400 Bad Request
        """
        # ARRANGE
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already signed up
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        
        # ASSERT
        assert response.status_code == 400
        data = response.json()
        assert "already signed up" in data["detail"].lower() or "duplicate" in data["detail"].lower()

    def test_signup_to_nonexistent_activity(self, client):
        """
        Test: Cannot sign up to non-existent activity
        
        AAA Pattern:
        - ARRANGE: Prepare non-existent activity name
        - ACT: Try to signup
        - ASSERT: Verify 404 Not Found
        """
        # ARRANGE
        activity_name = "NonExistent Club"
        email = "user@test.com"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        
        # ASSERT
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_signup_missing_email_parameter(self, client):
        """
        Test: Signup without email parameter returns error
        
        AAA Pattern:
        - ARRANGE: (implicit)
        - ACT: POST without email query parameter
        - ASSERT: Verify 422 Unprocessable Entity
        """
        # ARRANGE
        activity_name = "Soccer Team"
        
        # ACT
        response = client.post(f"/activities/{activity_name}/signup")
        
        # ASSERT
        assert response.status_code == 422

    def test_signup_response_format(self, client):
        """
        Test: Signup response has correct JSON format
        
        AAA Pattern:
        - ARRANGE: Prepare valid signup data
        - ACT: Send signup request
        - ASSERT: Verify response structure
        """
        # ARRANGE
        activity_name = "Art Club"
        email = "artist@test.com"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        data = response.json()
        
        # ASSERT
        assert "message" in data
        assert isinstance(data["message"], str)
        assert len(data["message"]) > 0

    def test_multiple_users_can_signup_same_activity(self, client):
        """
        Test: Multiple different users can sign up to same activity
        
        AAA Pattern:
        - ARRANGE: Prepare list of emails
        - ACT: Sign up each user
        - ASSERT: Verify all are in participants
        """
        # ARRANGE
        activity_name = "Drama Club"
        emails = ["actor1@test.com", "actor2@test.com", "actor3@test.com"]
        
        # ACT
        for email in emails:
            response = client.post(
                f"/activities/{activity_name}/signup?email={email}",
                
            )
            assert response.status_code == 200
        
        # ASSERT - Verify all in list
        get_response = client.get("/activities")
        participants = get_response.json()[activity_name]["participants"]
        for email in emails:
            assert email in participants
        assert len(participants) == 3
