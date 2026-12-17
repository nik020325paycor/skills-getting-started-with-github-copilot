"""Tests for DELETE /activities/{activity_name}/unregister endpoint"""

import pytest


class TestUnregister:
    """Tests for user unregister functionality"""

    def test_successful_unregister(self, client):
        """
        Test: Participant can be unregistered from activity
        
        AAA Pattern:
        - ARRANGE: Identify existing participant
        - ACT: Send DELETE unregister request
        - ASSERT: Verify 200 and participant removed
        """
        # ARRANGE
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Exists initially
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ASSERT
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]

    def test_unregister_actually_removes_participant(self, client):
        """
        Test: After unregister, participant is not in list
        
        AAA Pattern:
        - ARRANGE: Identify participant
        - ACT: Unregister, then fetch activities
        - ASSERT: Verify not in list
        """
        # ARRANGE
        activity_name = "Chess Club"
        email = "daniel@mergington.edu"
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        get_response = client.get("/activities")
        participants = get_response.json()[activity_name]["participants"]
        
        # ASSERT
        assert response.status_code == 200
        assert email not in participants
        assert len(participants) == 1

    def test_unregister_nonexistent_participant(self, client):
        """
        Test: Cannot unregister participant not in activity
        
        AAA Pattern:
        - ARRANGE: Prepare non-existent participant email
        - ACT: Send DELETE request
        - ASSERT: Verify 404
        """
        # ARRANGE
        activity_name = "Chess Club"
        email = "nothere@test.com"
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ASSERT
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_unregister_from_nonexistent_activity(self, client):
        """
        Test: Cannot unregister from activity that doesn't exist
        
        AAA Pattern:
        - ARRANGE: Prepare non-existent activity name
        - ACT: Send DELETE request
        - ASSERT: Verify 404
        """
        # ARRANGE
        activity_name = "Fake Club"
        email = "user@test.com"
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ASSERT
        assert response.status_code == 404

    def test_unregister_twice_fails_second_time(self, client):
        """
        Test: Cannot unregister twice (second time gets 404)
        
        AAA Pattern:
        - ARRANGE: Identify participant
        - ACT: Unregister once (success), then again
        - ASSERT: First succeeds, second fails with 404
        """
        # ARRANGE
        activity_name = "Programming Class"
        email = "emma@mergington.edu"
        
        # ACT - First unregister
        response1 = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ACT - Second unregister (should fail)
        response2 = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ASSERT
        assert response1.status_code == 200
        assert response2.status_code == 404

    def test_unregister_missing_email_parameter(self, client):
        """
        Test: Unregister without email parameter returns error
        
        AAA Pattern:
        - ARRANGE: (implicit)
        - ACT: DELETE without email parameter
        - ASSERT: Verify 422
        """
        # ARRANGE
        activity_name = "Chess Club"
        
        # ACT
        response = client.delete(f"/activities/{activity_name}/unregister")
        
        # ASSERT
        assert response.status_code == 422
