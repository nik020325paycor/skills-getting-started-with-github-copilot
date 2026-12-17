"""Integration tests for multi-endpoint workflows"""

import pytest


class TestIntegration:
    """Tests for complete user workflows"""

    def test_signup_then_unregister_workflow(self, client):
        """
        Test: User can sign up and then unregister (complete lifecycle)
        
        AAA Pattern:
        - ARRANGE: Prepare user data
        - ACT: Sign up, then unregister
        - ASSERT: Verify state changes
        """
        # ARRANGE
        activity_name = "Soccer Team"
        email = "player@test.com"
        
        # ACT - Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        
        # ACT - Verify participant added
        get_response = client.get("/activities")
        participants_after_signup = get_response.json()[activity_name]["participants"]
        
        # ACT - Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ACT - Verify participant removed
        final_response = client.get("/activities")
        participants_final = final_response.json()[activity_name]["participants"]
        
        # ASSERT
        assert signup_response.status_code == 200
        assert email in participants_after_signup
        assert unregister_response.status_code == 200
        assert email not in participants_final

    def test_multiple_signups_and_verify_list(self, client):
        """
        Test: Multiple signups appear in activity list correctly
        
        AAA Pattern:
        - ARRANGE: Prepare list of users
        - ACT: Sign up all users
        - ASSERT: Verify all in participants list
        """
        # ARRANGE
        activity_name = "Basketball Team"
        players = ["player1@test.com", "player2@test.com", "player3@test.com"]
        
        # ACT - Sign up all
        for player in players:
            response = client.post(
                f"/activities/{activity_name}/signup?email={player}",
                
            )
            assert response.status_code == 200
        
        # ACT - Get activities
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        
        # ASSERT
        assert len(participants) == 3
        for player in players:
            assert player in participants

    def test_signup_unregister_signup_again(self, client):
        """
        Test: User can re-signup after unregistering
        
        AAA Pattern:
        - ARRANGE: Prepare user data
        - ACT: Sign up, unregister, sign up again
        - ASSERT: Final state has user
        """
        # ARRANGE
        activity_name = "Art Club"
        email = "artist@test.com"
        
        # ACT - First signup
        response1 = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        
        # ACT - Unregister
        response2 = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            
        )
        
        # ACT - Sign up again
        response3 = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            
        )
        
        # ACT - Verify in list
        final = client.get("/activities")
        participants = final.json()[activity_name]["participants"]
        
        # ASSERT
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert response3.status_code == 200
        assert email in participants

    def test_activities_independent(self, client):
        """
        Test: Signup to one activity doesn't affect others
        
        AAA Pattern:
        - ARRANGE: Prepare users and activities
        - ACT: Sign up to one activity
        - ASSERT: Other activities unaffected
        """
        # ARRANGE
        user = "student@test.com"
        activity1 = "Soccer Team"
        activity2 = "Drama Club"
        
        # ACT - Get initial state
        initial = client.get("/activities")
        soccer_before = len(initial.json()[activity1]["participants"])
        drama_before = len(initial.json()[activity2]["participants"])
        
        # ACT - Sign up to Soccer only
        client.post(
            f"/activities/{activity1}/signup?email={user}",
            
        )
        
        # ACT - Check state
        final = client.get("/activities")
        soccer_after = len(final.json()[activity1]["participants"])
        drama_after = len(final.json()[activity2]["participants"])
        
        # ASSERT
        assert soccer_after == soccer_before + 1
        assert drama_after == drama_before
