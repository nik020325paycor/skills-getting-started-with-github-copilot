# FastAPI School Activities API - Comprehensive Testing Plan

## 1. Test Framework & Tools

### Primary Framework: **pytest**
- **Why**: Industry standard for Python testing, excellent FastAPI support
- **Benefits**: Simple syntax, great fixtures, extensive plugins
- **Already configured**: `pytest.ini` exists in repo

### Testing Client: **httpx**
- **Why**: Recommended by FastAPI docs, already in requirements.txt
- **Features**: Async-compatible, test-friendly HTTP client

### Additional Tools:
- **pytest-asyncio** (optional): If we add async endpoints later
- **pytest-cov** (optional): For coverage reports
- **pytest-mock** (optional): For mocking external dependencies (future need)

### Dependencies (to add to requirements.txt):
```
pytest>=7.0.0
httpx>=0.23.0
pytest-cov>=4.0.0  # For coverage reporting
```

---

## 2. Directory Structure

```
/workspaces/skills-getting-started-with-github-copilot/
├── src/
│   ├── app.py                 # Main application
│   └── static/                # Existing static files
├── tests/                      # NEW: Test directory
│   ├── __init__.py            # Makes tests a package
│   ├── conftest.py            # Shared fixtures and configuration
│   ├── test_activities.py     # Tests for GET /activities
│   ├── test_signup.py         # Tests for POST signup
│   ├── test_unregister.py     # Tests for DELETE unregister
│   └── test_integration.py    # End-to-end workflow tests
├── requirements.txt           # Update with test dependencies
├── pytest.ini                 # Already exists, no changes needed
└── TESTING_PLAN.md           # This file
```

---

## 3. Test Categories

### A. **Unit Tests** (Isolated function logic)
- Test individual endpoint behavior
- Mock or isolate the activities database
- Verify response format and status codes

### B. **Integration Tests** (Full request flow)
- Test endpoints with real in-memory database
- Verify state changes persist across requests
- Test multiple operations in sequence

### C. **Edge Case Tests** (Boundary conditions)
- Empty inputs
- Duplicate operations
- Capacity limits
- Special characters in emails/names

### D. **Error Handling Tests** (Expected failures)
- Invalid activity names
- Duplicate signups
- Unregistering non-existent participants
- Malformed requests

---

## 4. Specific Test Cases

### **GET /activities Endpoint Tests**

| Test ID | Test Name | Input | Expected Output | Priority |
|---------|-----------|-------|-----------------|----------|
| GET-1 | Return all activities | None | 200 OK with all 9 activities | P0 |
| GET-2 | Verify activity structure | None | Each activity has: description, schedule, max_participants, participants | P0 |
| GET-3 | Verify participants list | None | Chess Club has 2, Soccer Team has 0 | P1 |
| GET-4 | Response type is JSON | None | Content-Type: application/json | P1 |
| GET-5 | Response is dict of activities | None | Type is object/dict (not array) | P1 |
| GET-6 | No null fields | None | No null values in response | P2 |

### **POST /activities/{activity_name}/signup Tests**

| Test ID | Test Name | Input | Expected | Status | Priority |
|---------|-----------|-------|----------|--------|----------|
| SIGN-1 | Successful signup to empty activity | Soccer Team, john@test.com | 200 OK, message contains both | P0 |
| SIGN-2 | Successful signup to activity with participants | Chess Club, new@test.com | 200 OK, participant added | P0 |
| SIGN-3 | Duplicate signup rejected | Chess Club, michael@mergington.edu (already there) | 400 Bad Request | P0 |
| SIGN-4 | Invalid activity name | NonExistent, test@test.com | 404 Not Found | P0 |
| SIGN-5 | Email is required parameter | Soccer Team, (no email) | 422 Unprocessable Entity | P1 |
| SIGN-6 | Activity name is required | (no name), test@test.com | 404 or 422 | P1 |
| SIGN-7 | Participant actually added to list | Basketball, test@test.com | Verify in GET /activities | P0 |
| SIGN-8 | Email with special chars | Activity, test+tag@example.com | 200 OK | P2 |
| SIGN-9 | Email validation - accepts valid formats | Soccer, valid.email@domain.co.uk | 200 OK | P1 |
| SIGN-10 | Email case sensitivity | Soccer, John@TEST.com and john@test.com | Both should work (email case-sensitive) | P2 |
| SIGN-11 | Long email string | Soccer, verylongemailaddress...@example.com | 200 OK | P2 |
| SIGN-12 | Multiple users can sign up same activity | Basketball, user1@test.com then user2@test.com | Both succeed | P0 |
| SIGN-13 | Response format | Soccer, test@test.com | JSON: {"message": "Signed up..."} | P1 |
| SIGN-14 | Message contains email and activity | Soccer, john@test.com | Message has both values | P1 |

### **DELETE /activities/{activity_name}/unregister Tests**

| Test ID | Test Name | Input | Expected | Status | Priority |
|---------|-----------|-------|----------|--------|----------|
| UNREG-1 | Successful unregister from activity | Chess Club, michael@mergington.edu | 200 OK, participant removed | P0 |
| UNREG-2 | Unregister non-existent participant | Chess Club, nothere@test.com | 404 Not Found | P0 |
| UNREG-3 | Unregister from non-existent activity | FakeClub, test@test.com | 404 Not Found | P0 |
| UNREG-4 | Participant actually removed | Chess Club, daniel@mergington.edu | Verify not in GET /activities | P0 |
| UNREG-5 | Empty activity can be unregistered from | Basketball, test@test.com (after signup then unregister) | 200 OK | P1 |
| UNREG-6 | Email parameter required | Chess Club, (no email) | 422 Unprocessable Entity | P1 |
| UNREG-7 | Activity name required | (no name), test@test.com | 422 or 404 | P1 |
| UNREG-8 | Email case sensitivity | Chess Club, Michael@MERGINGTON.EDU vs michael@mergington.edu | Only exact match works | P2 |
| UNREG-9 | Response format | Chess Club, michael@mergington.edu | JSON: {"message": "Unregistered..."} | P1 |
| UNREG-10 | Message contains email and activity | Chess Club, michael@mergington.edu | Message has both values | P1 |
| UNREG-11 | Cannot unregister twice | Chess Club, michael@mergington.edu | First succeeds, second gets 404 | P1 |

### **Integration/Workflow Tests**

| Test ID | Test Name | Scenario | Expected | Priority |
|---------|-----------|----------|----------|----------|
| INT-1 | Sign up then unregister | Sign up new@test.com to Soccer, then unregister same | Both succeed, state correct | P0 |
| INT-2 | Multiple signups then verify list | Sign up 3 users to Basketball, verify GET shows all 3 | Participant list correct | P0 |
| INT-3 | Signup, unregister, signup again | Same email, same activity | Both signups succeed after unregister | P0 |
| INT-4 | No cross-activity contamination | Sign up to Soccer, verify not in Basketball | Activities independent | P1 |
| INT-5 | Participant list order preserved | Multiple signups | List contains all in reasonable order | P2 |
| INT-6 | Database persists within session | Multiple requests | In-memory state preserved | P0 |

---

## 5. Edge Cases & Potential Breaking Scenarios

### **Email Validation**
- ✓ Duplicate detection is case-sensitive (michael@... vs Michael@...)
- ✓ Special characters in emails (john+tag@example.com, first.last@domain.com)
- ✓ Email addresses with subdomains
- ⚠️ **Issue**: No actual email format validation (accepts invalid emails like "notanemail")
- ⚠️ **Issue**: Empty string accepted as email

### **Activity Names**
- ✓ Activity names are case-sensitive ("Soccer Team" ≠ "soccer team")
- ✓ Leading/trailing spaces matter ("Soccer Team" ≠ " Soccer Team ")
- ⚠️ **Issue**: No validation for non-existent activities until comparison

### **Capacity Limits**
- ✓ max_participants field exists but not enforced
- ⚠️ **Issue**: Users can exceed max_participants with current code
- ⚠️ **Issue**: No enrollment cap enforcement

### **State & Concurrency**
- ✓ In-memory database (no persistence across server restarts)
- ⚠️ **Issue**: Race conditions possible with concurrent requests
- ⚠️ **Issue**: No transaction support

### **Request Validation**
- ✓ Missing query parameters return 422
- ✓ Activity name as path parameter
- ⚠️ **Issue**: Empty string for activity_name might be accepted

### **Response Consistency**
- ✓ Error responses use HTTPException with status codes
- ⚠️ **Issue**: Error message format varies

---

## 6. Implementation Roadmap

### **Phase 1: Foundation** (Priority: HIGH)
- [ ] Create tests directory structure
- [ ] Set up conftest.py with fixtures
- [ ] Add pytest to requirements.txt
- [ ] Write test_activities.py (GET endpoint tests)

### **Phase 2: Core Functionality** (Priority: HIGH)
- [ ] Write test_signup.py (POST endpoint tests)
- [ ] Write test_unregister.py (DELETE endpoint tests)
- [ ] Run all tests and fix any failures

### **Phase 3: Integration & Edge Cases** (Priority: MEDIUM)
- [ ] Write test_integration.py (workflow tests)
- [ ] Add edge case tests to each file
- [ ] Verify all 40+ test cases pass

### **Phase 4: Quality & Coverage** (Priority: MEDIUM)
- [ ] Run pytest with coverage report
- [ ] Aim for 100% line coverage
- [ ] Add any missing edge case tests
- [ ] Document any known limitations

### **Phase 5: CI/CD** (Priority: LOW)
- [ ] Add GitHub Actions workflow to run tests
- [ ] Fail PR if tests don't pass
- [ ] Display coverage badge

---

## 7. AAA Testing Pattern (Arrange-Act-Assert)

All tests should follow the **AAA pattern** for clarity and maintainability:

### **Pattern Explanation**

```python
def test_example(client):
    # ARRANGE: Set up test data and preconditions
    activity_name = "Soccer Team"
    email = "john@test.com"
    
    # ACT: Execute the action being tested
    response = client.post(
        f"/activities/{activity_name}/signup?email={email}",
        method="POST"
    )
    
    # ASSERT: Verify the results
    assert response.status_code == 200
    data = response.json()
    assert "Signed up" in data["message"]
```

### **Benefits**
✅ Clear separation of test setup, execution, and verification  
✅ Easy to understand what each part does  
✅ Easier to maintain and modify tests  
✅ Better error messages when assertions fail  

---

## 8. Code Examples Using AAA Pattern

### **conftest.py** - Shared Fixtures
```python
"""Shared pytest fixtures and configuration"""

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities as app_activities


@pytest.fixture
def client():
    """Provide a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset activities to known state before each test"""
    # ARRANGE: Define the initial state
    original = {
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
            "description": "Practice soccer skills and compete in team matches",
            "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
            "max_participants": 22,
            "participants": []
        },
        "Basketball Team": {
            "description": "Develop basketball techniques and play competitive games",
            "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
            "max_participants": 15,
            "participants": []
        },
        "Art Club": {
            "description": "Explore drawing, painting, and other visual art techniques",
            "schedule": "Mondays, 3:30 PM - 5:00 PM",
            "max_participants": 18,
            "participants": []
        },
        "Drama Club": {
            "description": "Learn acting skills and prepare performances for the school",
            "schedule": "Wednesdays, 3:30 PM - 5:30 PM",
            "max_participants": 20,
            "participants": []
        },
        "Science Club": {
            "description": "Conduct experiments and explore scientific concepts",
            "schedule": "Thursdays, 3:30 PM - 5:00 PM",
            "max_participants": 16,
            "participants": []
        },
        "Debate Team": {
            "description": "Build public speaking and critical thinking skills through debates",
            "schedule": "Fridays, 4:00 PM - 5:30 PM",
            "max_participants": 14,
            "participants": []
        }
    }
    
    # ACT: Clear and reset the database
    app_activities.clear()
    app_activities.update(original)
    yield
    
    # ASSERT: Cleanup after test (restore original state)
    app_activities.clear()
    app_activities.update(original)
```

### **test_activities.py** - GET Endpoint Tests (AAA Pattern)
```python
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
```

### **test_signup.py** - POST Signup Tests (AAA Pattern)
```python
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
            f"/activities/{activity_name}/signup?email={email}",
            method="POST"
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
            method="POST"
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
            method="POST"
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
            method="POST"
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
            method="POST"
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
                method="POST"
            )
            assert response.status_code == 200
        
        # ASSERT - Verify all in list
        get_response = client.get("/activities")
        participants = get_response.json()[activity_name]["participants"]
        for email in emails:
            assert email in participants
        assert len(participants) == 3
```

### **test_unregister.py** - DELETE Unregister Tests (AAA Pattern)
```python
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
            method="DELETE"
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
            method="DELETE"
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
            method="DELETE"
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
            method="DELETE"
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
            method="DELETE"
        )
        
        # ACT - Second unregister (should fail)
        response2 = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            method="DELETE"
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
```

### **test_integration.py** - Integration Tests (AAA Pattern)
```python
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
            method="POST"
        )
        
        # ACT - Verify participant added
        get_response = client.get("/activities")
        participants_after_signup = get_response.json()[activity_name]["participants"]
        
        # ACT - Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            method="DELETE"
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
                method="POST"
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
            method="POST"
        )
        
        # ACT - Unregister
        response2 = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            method="DELETE"
        )
        
        # ACT - Sign up again
        response3 = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            method="POST"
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
            method="POST"
        )
        
        # ACT - Check state
        final = client.get("/activities")
        soccer_after = len(final.json()[activity1]["participants"])
        drama_after = len(final.json()[activity2]["participants"])
        
        # ASSERT
        assert soccer_after == soccer_before + 1
        assert drama_after == drama_before
```

---
            "max_participants": 15,
            "participants": []
        },
        "Art Club": {
            "description": "Explore drawing, painting, and other visual art techniques",
            "schedule": "Mondays, 3:30 PM - 5:00 PM",
            "max_participants": 18,
            "participants": []
        },
        "Drama Club": {
            "description": "Learn acting skills and prepare performances for the school",
            "schedule": "Wednesdays, 3:30 PM - 5:30 PM",
            "max_participants": 20,
            "participants": []
        },
        "Science Club": {
            "description": "Conduct experiments and explore scientific concepts",
            "schedule": "Thursdays, 3:30 PM - 5:00 PM",
            "max_participants": 16,
            "participants": []
        },
        "Debate Team": {
            "description": "Build public speaking and critical thinking skills through debates",
            "schedule": "Fridays, 4:00 PM - 5:30 PM",
            "max_participants": 14,
            "participants": []
        }
    }
    
    # Clear and reset
    app_activities.clear()
    app_activities.update(original)
    yield
    # Cleanup after test
    app_activities.clear()
    app_activities.update(original)
```

### **test_activities.py** - GET Endpoint Tests
```python
"""Tests for GET /activities endpoint"""

import pytest


class TestGetActivities:
    """Tests for retrieving all activities"""

    def test_get_activities_returns_200(self, client):
        """Test: GET /activities returns 200 OK"""
        response = client.get("/activities")
        assert response.status_code == 200

    def test_get_activities_returns_dict(self, client):
        """Test: Response is a dictionary/object"""
        response = client.get("/activities")
        data = response.json()
        assert isinstance(data, dict)

    def test_get_activities_contains_all_activities(self, client):
        """Test: All 9 activities are present"""
        response = client.get("/activities")
        data = response.json()
        
        expected_activities = [
            "Chess Club", "Programming Class", "Gym Class",
            "Soccer Team", "Basketball Team", "Art Club",
            "Drama Club", "Science Club", "Debate Team"
        ]
        
        for activity in expected_activities:
            assert activity in data

    def test_get_activities_has_correct_structure(self, client):
        """Test: Each activity has required fields"""
        response = client.get("/activities")
        data = response.json()
        
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        for activity_name, activity_data in data.items():
            for field in required_fields:
                assert field in activity_data, f"Missing field '{field}' in {activity_name}"

    def test_get_activities_participants_is_list(self, client):
        """Test: Participants field is a list"""
        response = client.get("/activities")
        data = response.json()
        
        for activity_name, activity_data in data.items():
            assert isinstance(activity_data["participants"], list), \
                f"{activity_name} participants should be a list"

    def test_get_activities_initial_state(self, client):
        """Test: Chess Club has 2 participants, Soccer Team is empty"""
        response = client.get("/activities")
        data = response.json()
        
        assert len(data["Chess Club"]["participants"]) == 2
        assert "michael@mergington.edu" in data["Chess Club"]["participants"]
        assert "daniel@mergington.edu" in data["Chess Club"]["participants"]
        assert len(data["Soccer Team"]["participants"]) == 0

    def test_get_activities_response_type_json(self, client):
        """Test: Response content-type is application/json"""
        response = client.get("/activities")
        assert "application/json" in response.headers.get("content-type", "")
```

### **test_signup.py** - POST Endpoint Tests
```python
"""Tests for POST /activities/{activity_name}/signup endpoint"""

import pytest


class TestSignupSuccess:
    """Successful signup scenarios"""

    def test_signup_to_empty_activity(self, client):
        """Test: Sign up to activity with no participants"""
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "newstudent@test.com"}
        )
        assert response.status_code == 200
        
        # Verify message in response
        data = response.json()
        assert "message" in data
        assert "newstudent@test.com" in data["message"]
        assert "Soccer Team" in data["message"]

    def test_signup_to_activity_with_participants(self, client):
        """Test: Sign up to activity that already has participants"""
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "newmember@test.com"}
        )
        assert response.status_code == 200

    def test_signup_participant_added_to_list(self, client):
        """Test: Participant actually added to activity"""
        email = "verify@test.com"
        activity = "Basketball Team"
        
        # Signup
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Verify via GET
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        assert email in participants

    def test_signup_multiple_users_same_activity(self, client):
        """Test: Multiple users can join same activity"""
        activity = "Art Club"
        users = ["user1@test.com", "user2@test.com", "user3@test.com"]
        
        for email in users:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify all added
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        for email in users:
            assert email in participants


class TestSignupErrors:
    """Error scenarios for signup"""

    def test_signup_duplicate_email_rejected(self, client):
        """Test: Signing up with duplicate email returns 400"""
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "michael@mergington.edu"}  # Already signed up
        )
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"].lower()

    def test_signup_invalid_activity_404(self, client):
        """Test: Non-existent activity returns 404"""
        response = client.post(
            "/activities/Nonexistent Activity/signup",
            params={"email": "test@test.com"}
        )
        assert response.status_code == 404

    def test_signup_missing_email_422(self, client):
        """Test: Missing email parameter returns 422"""
        response = client.post(
            "/activities/Soccer Team/signup"
        )
        assert response.status_code == 422

    def test_signup_missing_activity_name(self, client):
        """Test: Missing activity name in path"""
        response = client.post(
            "/activities//signup",
            params={"email": "test@test.com"}
        )
        # Should return 404 or 405
        assert response.status_code in [404, 405]

    def test_signup_case_sensitive_activity_name(self, client):
        """Test: Activity names are case-sensitive"""
        response = client.post(
            "/activities/soccer team/signup",  # lowercase
            params={"email": "test@test.com"}
        )
        assert response.status_code == 404

    def test_signup_case_sensitive_email_duplicate(self, client):
        """Test: Email duplicate check might be case-sensitive"""
        # This documents current behavior - emails are case-sensitive
        email = "Michael@mergington.edu"  # Different case
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        # With current implementation, this succeeds (no case-insensitive check)
        # This is a potential bug to document


class TestSignupEdgeCases:
    """Edge cases for signup"""

    def test_signup_email_with_special_chars(self, client):
        """Test: Email with special characters"""
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "john+tag@example.co.uk"}
        )
        assert response.status_code == 200

    def test_signup_long_email(self, client):
        """Test: Very long email address"""
        long_email = "verylongemailaddressthatstillshouldworkforthistest@subdomain.example.com"
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": long_email}
        )
        assert response.status_code == 200

    def test_signup_response_format(self, client):
        """Test: Response is properly formatted JSON"""
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "format@test.com"}
        )
        data = response.json()
        assert "message" in data
        assert isinstance(data["message"], str)
```

### **test_unregister.py** - DELETE Endpoint Tests
```python
"""Tests for DELETE /activities/{activity_name}/unregister endpoint"""

import pytest


class TestUnregisterSuccess:
    """Successful unregister scenarios"""

    def test_unregister_existing_participant(self, client):
        """Test: Unregister existing participant"""
        response = client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "michael@mergington.edu"}
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "michael@mergington.edu" in data["message"]

    def test_unregister_participant_removed_from_list(self, client):
        """Test: Participant actually removed"""
        email = "michael@mergington.edu"
        activity = "Chess Club"
        
        # Unregister
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Verify via GET
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        assert email not in participants

    def test_unregister_then_signup_again(self, client):
        """Test: Can signup after unregistering"""
        email = "michael@mergington.edu"
        activity = "Chess Club"
        
        # Unregister
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Sign up again
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert response.status_code == 200


class TestUnregisterErrors:
    """Error scenarios for unregister"""

    def test_unregister_nonexistent_participant(self, client):
        """Test: Unregister non-existent participant returns 404"""
        response = client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "nothere@test.com"}
        )
        assert response.status_code == 404
        assert "participant" in response.json()["detail"].lower()

    def test_unregister_nonexistent_activity(self, client):
        """Test: Unregister from non-existent activity returns 404"""
        response = client.delete(
            "/activities/Fake Activity/unregister",
            params={"email": "test@test.com"}
        )
        assert response.status_code == 404

    def test_unregister_missing_email_422(self, client):
        """Test: Missing email parameter returns 422"""
        response = client.delete(
            "/activities/Chess Club/unregister"
        )
        assert response.status_code == 422

    def test_unregister_twice_fails_second_time(self, client):
        """Test: Second unregister of same person fails"""
        email = "michael@mergington.edu"
        activity = "Chess Club"
        
        # First unregister
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Second unregister
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert response.status_code == 404
```

### **test_integration.py** - Workflow Tests
```python
"""Integration tests for complete workflows"""

import pytest


class TestSignupUnregisterWorkflow:
    """Complete signup and unregister workflows"""

    def test_signup_unregister_signup_workflow(self, client):
        """Test: Sign up, unregister, sign up again"""
        email = "workflow@test.com"
        activity = "Soccer Team"
        
        # First signup
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Unregister
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Signup again
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Verify in final state
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        assert email in participants

    def test_multiple_signups_persist(self, client):
        """Test: Multiple signups are all reflected in GET"""
        activity = "Drama Club"
        emails = [f"user{i}@test.com" for i in range(1, 4)]
        
        # Sign up all
        for email in emails:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify all present
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        for email in emails:
            assert email in participants
        
        assert len(participants) == len(emails)

    def test_activities_independent(self, client):
        """Test: Participants in one activity don't affect others"""
        email = "independent@test.com"
        activity1 = "Soccer Team"
        activity2 = "Basketball Team"
        
        # Sign up to activity 1
        response = client.post(
            f"/activities/{activity1}/signup",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Verify not in activity 2
        response = client.get("/activities")
        data = response.json()
        assert email in data[activity1]["participants"]
        assert email not in data[activity2]["participants"]
```

---

## 8. Running the Tests

### **Install dependencies:**
```bash
pip install -r requirements.txt
```

### **Run all tests:**
```bash
pytest tests/
```

### **Run with verbose output:**
```bash
pytest tests/ -v
```

### **Run with coverage report:**
```bash
pytest tests/ --cov=src --cov-report=html
```

### **Run specific test file:**
```bash
pytest tests/test_activities.py -v
```

### **Run specific test:**
```bash
pytest tests/test_signup.py::TestSignupSuccess::test_signup_to_empty_activity -v
```

### **Stop on first failure:**
```bash
pytest tests/ -x
```

---

## 9. Known Limitations & Future Improvements

### Current Implementation Gaps:
1. **No email validation** - Accepts invalid email formats
2. **No capacity enforcement** - Users can exceed max_participants
3. **No authentication** - Any client can sign up/unregister anyone
4. **Case-sensitive duplicate detection** - michael@... vs Michael@... treated as different
5. **Race conditions** - Concurrent requests could cause issues
6. **No persistence** - Data lost on server restart

### Tests Document These Gaps:
- Tests marked with ⚠️ above will reveal these limitations
- Some tests may fail until bugs are fixed
- This is valuable information for future development

---

## 10. Success Criteria

✅ **Phase 1 Complete**: All GET tests pass (5+ tests)
✅ **Phase 2 Complete**: All POST & DELETE tests pass (20+ tests)
✅ **Phase 3 Complete**: All integration tests pass (5+ tests)
✅ **Phase 4 Complete**: 100% code coverage, 40+ test cases
✅ **Phase 5 Complete**: CI/CD pipeline runs tests automatically

---

## Quick Start Checklist

- [ ] Update requirements.txt with pytest dependencies
- [ ] Create tests/ directory
- [ ] Create tests/__init__.py (empty file)
- [ ] Create tests/conftest.py (copy code from Section 7)
- [ ] Create tests/test_activities.py (copy code from Section 7)
- [ ] Create tests/test_signup.py (copy code from Section 7)
- [ ] Create tests/test_unregister.py (copy code from Section 7)
- [ ] Create tests/test_integration.py (copy code from Section 7)
- [ ] Run: `pytest tests/ -v`
- [ ] Verify all tests pass
- [ ] Run: `pytest tests/ --cov=src`
- [ ] Review coverage report
