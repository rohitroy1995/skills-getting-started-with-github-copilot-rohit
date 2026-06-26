"""
Tests for the High School Activities API
Uses AAA (Arrange-Act-Assert) pattern for clear test structure
"""
import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client, fresh_activities):
        """
        ARRANGE: Activities fixture is set up
        ACT: Make GET request to /activities
        ASSERT: Response contains all activities with correct structure
        """
        # Arrange is implicit via fixtures
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        
        # Verify all activities are present
        assert len(data) == 3
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Gym Class" in data
    
    def test_get_activities_contains_participant_info(self, client, fresh_activities):
        """
        ARRANGE: Activities fixture is set up
        ACT: Make GET request to /activities
        ASSERT: Response includes participants list for each activity
        """
        # Arrange is implicit via fixtures
        
        # Act
        response = client.get("/activities")
        
        # Assert
        data = response.json()
        chess_club = data["Chess Club"]
        
        assert "participants" in chess_club
        assert isinstance(chess_club["participants"], list)
        assert "michael@mergington.edu" in chess_club["participants"]
        assert "daniel@mergington.edu" in chess_club["participants"]


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_new_participant_success(self, client, fresh_activities):
        """
        ARRANGE: Valid activity exists with available spots
        ACT: Sign up a new participant
        ASSERT: Participant is added and response confirms success
        """
        # Arrange
        activity_name = "Chess Club"
        email = "newemail@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Signed up {email} for {activity_name}"
        
        # Verify participant was added
        activities_response = client.get("/activities")
        updated_activities = activities_response.json()
        assert email in updated_activities[activity_name]["participants"]
    
    def test_signup_duplicate_participant_fails(self, client, fresh_activities):
        """
        ARRANGE: Participant already signed up for activity
        ACT: Attempt to sign up the same participant again
        ASSERT: Request fails with 400 status and appropriate error message
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already in participants
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"].lower()
    
    def test_signup_nonexistent_activity_fails(self, client, fresh_activities):
        """
        ARRANGE: Activity does not exist
        ACT: Attempt to sign up for nonexistent activity
        ASSERT: Request fails with 404 status
        """
        # Arrange
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_signup_activity_at_capacity_fails(self, client, fresh_activities):
        """
        ARRANGE: Activity has reached max capacity
        ACT: Attempt to sign up for activity with no available spots
        ASSERT: Request fails with 400 status and capacity message
        """
        # Arrange
        activity_name = "Programming Class"
        # Set max_participants to current number to simulate full capacity
        fresh_activities[activity_name]["max_participants"] = len(
            fresh_activities[activity_name]["participants"]
        )
        email = "newstudent@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "capacity" in response.json()["detail"].lower()


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""
    
    def test_unregister_participant_success(self, client, fresh_activities):
        """
        ARRANGE: Participant is signed up for activity
        ACT: Unregister the participant
        ASSERT: Participant is removed and response confirms success
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Verify participant is there before
        activities_before = client.get("/activities").json()
        assert email in activities_before[activity_name]["participants"]
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Unregistered {email} from {activity_name}"
        
        # Verify participant was removed
        activities_after = client.get("/activities").json()
        assert email not in activities_after[activity_name]["participants"]
    
    def test_unregister_nonexistent_activity_fails(self, client, fresh_activities):
        """
        ARRANGE: Activity does not exist
        ACT: Attempt to unregister from nonexistent activity
        ASSERT: Request fails with 404 status
        """
        # Arrange
        activity_name = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_unregister_participant_not_signed_up_fails(self, client, fresh_activities):
        """
        ARRANGE: Participant is not signed up for activity
        ACT: Attempt to unregister participant who is not signed up
        ASSERT: Request fails with 400 status and appropriate error message
        """
        # Arrange
        activity_name = "Gym Class"
        email = "notsignup@mergington.edu"  # Not in participants
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"].lower()
