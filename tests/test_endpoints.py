"""
Comprehensive tests for the FastAPI activities management application.
Tests all endpoints with both happy path and error cases.
"""

import pytest


class TestRootEndpoint:
    """Tests for the GET / endpoint."""

    def test_root_redirects_to_index(self, client):
        """Test that GET / redirects to /static/index.html."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]


class TestGetActivitiesEndpoint:
    """Tests for the GET /activities endpoint."""

    def test_get_all_activities_success(self, client):
        """Test that GET /activities returns all activities."""
        response = client.get("/activities")
        assert response.status_code == 200
        
        activities = response.json()
        assert len(activities) == 9
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Soccer Team" in activities

    def test_get_activities_contains_required_fields(self, client):
        """Test that each activity has all required fields."""
        response = client.get("/activities")
        activities = response.json()
        
        required_fields = {"description", "schedule", "max_participants", "participants"}
        
        for activity_name, activity_data in activities.items():
            assert required_fields.issubset(activity_data.keys()), \
                f"Activity {activity_name} missing required fields"

    def test_get_activities_participants_is_list(self, client):
        """Test that participants field is a list."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_data["participants"], list), \
                f"Participants for {activity_name} should be a list"

    def test_get_activities_preserves_initial_participants(self, client):
        """Test that initial participants are returned correctly."""
        response = client.get("/activities")
        activities = response.json()
        
        # Chess Club should have initial participants
        assert "michael@mergington.edu" in activities["Chess Club"]["participants"]
        assert "daniel@mergington.edu" in activities["Chess Club"]["participants"]
        
        # Soccer Team should be empty
        assert len(activities["Soccer Team"]["participants"]) == 0


class TestSignupEndpoint:
    """Tests for the POST /activities/{activity_name}/signup endpoint."""

    def test_signup_success(self, client, sample_activity, sample_email):
        """Test successful signup adds participant to activity."""
        response = client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": sample_email}
        )
        assert response.status_code == 200
        
        result = response.json()
        assert "message" in result
        assert sample_email in result["message"]
        assert sample_activity in result["message"]

    def test_signup_participant_added_to_list(self, client, sample_activity, sample_email):
        """Test that signup actually adds participant to the activity's list."""
        # First, get activities before signup
        response_before = client.get("/activities")
        activities_before = response_before.json()
        initial_count = len(activities_before[sample_activity]["participants"])
        
        # Sign up
        client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": sample_email}
        )
        
        # Get activities after signup
        response_after = client.get("/activities")
        activities_after = response_after.json()
        final_count = len(activities_after[sample_activity]["participants"])
        
        assert final_count == initial_count + 1
        assert sample_email in activities_after[sample_activity]["participants"]

    def test_signup_nonexistent_activity_returns_404(self, client, nonexistent_activity, sample_email):
        """Test that signup to nonexistent activity returns 404."""
        response = client.post(
            f"/activities/{nonexistent_activity}/signup",
            params={"email": sample_email}
        )
        assert response.status_code == 404
        
        result = response.json()
        assert "detail" in result
        assert "not found" in result["detail"].lower()

    def test_signup_duplicate_returns_400(self, client, existing_email):
        """Test that duplicate signup returns 400."""
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": existing_email}
        )
        assert response.status_code == 400
        
        result = response.json()
        assert "detail" in result
        assert "already signed up" in result["detail"].lower()

    def test_signup_preserves_existing_participants(self, client, sample_activity, sample_email):
        """Test that signup doesn't remove existing participants."""
        # Get initial state
        response_before = client.get("/activities")
        initial_participants = response_before.json()[sample_activity]["participants"].copy()
        
        # Sign up new participant
        client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": sample_email}
        )
        
        # Check all initial participants are still there
        response_after = client.get("/activities")
        final_participants = response_after.json()[sample_activity]["participants"]
        
        for participant in initial_participants:
            assert participant in final_participants

    def test_signup_multiple_different_emails_same_activity(self, client, sample_activity):
        """Test that multiple different emails can sign up for the same activity."""
        email1 = "student1@mergington.edu"
        email2 = "student2@mergington.edu"
        
        # First signup
        response1 = client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": email1}
        )
        assert response1.status_code == 200
        
        # Second signup
        response2 = client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": email2}
        )
        assert response2.status_code == 200
        
        # Both should be in the participants list
        response = client.get("/activities")
        participants = response.json()[sample_activity]["participants"]
        assert email1 in participants
        assert email2 in participants


class TestRemoveParticipantEndpoint:
    """Tests for the DELETE /activities/{activity_name}/participants/{email} endpoint."""

    def test_remove_participant_success(self, client):
        """Test successful removal of a participant."""
        activity = "Chess Club"
        email = "michael@mergington.edu"
        
        # Verify participant is there
        response_before = client.get("/activities")
        assert email in response_before.json()[activity]["participants"]
        
        # Remove participant
        response = client.delete(
            f"/activities/{activity}/participants/{email}"
        )
        assert response.status_code == 200
        
        result = response.json()
        assert "message" in result
        assert email in result["message"]
        assert activity in result["message"]

    def test_remove_participant_removes_from_list(self, client):
        """Test that remove actually removes the participant from the list."""
        activity = "Chess Club"
        email = "michael@mergington.edu"
        
        # Remove participant
        client.delete(
            f"/activities/{activity}/participants/{email}"
        )
        
        # Verify removed
        response = client.get("/activities")
        assert email not in response.json()[activity]["participants"]

    def test_remove_nonexistent_activity_returns_404(self, client, nonexistent_activity, sample_email):
        """Test that removing from nonexistent activity returns 404."""
        response = client.delete(
            f"/activities/{nonexistent_activity}/participants/{sample_email}"
        )
        assert response.status_code == 404
        
        result = response.json()
        assert "detail" in result
        assert "not found" in result["detail"].lower()

    def test_remove_nonexistent_participant_returns_404(self, client, sample_activity):
        """Test that removing nonexistent participant returns 404."""
        email = "nonexistent@mergington.edu"
        
        response = client.delete(
            f"/activities/{sample_activity}/participants/{email}"
        )
        assert response.status_code == 404
        
        result = response.json()
        assert "detail" in result
        assert "not found" in result["detail"].lower()

    def test_remove_preserves_other_participants(self, client):
        """Test that removing one participant doesn't remove others."""
        activity = "Chess Club"
        email_to_remove = "michael@mergington.edu"
        email_to_keep = "daniel@mergington.edu"
        
        # Remove one participant
        client.delete(
            f"/activities/{activity}/participants/{email_to_remove}"
        )
        
        # Check that the other participant is still there
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        assert email_to_remove not in participants
        assert email_to_keep in participants

    def test_remove_then_can_resign_up(self, client, sample_activity, sample_email):
        """Test that after removing a participant, they can sign up again."""
        # Sign up
        response1 = client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": sample_email}
        )
        assert response1.status_code == 200
        
        # Remove
        response2 = client.delete(
            f"/activities/{sample_activity}/participants/{sample_email}"
        )
        assert response2.status_code == 200
        
        # Sign up again - should succeed
        response3 = client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": sample_email}
        )
        assert response3.status_code == 200


class TestIntegration:
    """Integration tests combining multiple operations."""

    def test_full_signup_and_removal_workflow(self, client, sample_activity, sample_email):
        """Test complete workflow: signup, verify, remove, verify."""
        # 1. Sign up
        signup_response = client.post(
            f"/activities/{sample_activity}/signup",
            params={"email": sample_email}
        )
        assert signup_response.status_code == 200
        
        # 2. Verify in list
        get_response = client.get("/activities")
        assert sample_email in get_response.json()[sample_activity]["participants"]
        
        # 3. Remove
        delete_response = client.delete(
            f"/activities/{sample_activity}/participants/{sample_email}"
        )
        assert delete_response.status_code == 200
        
        # 4. Verify removed
        get_response2 = client.get("/activities")
        assert sample_email not in get_response2.json()[sample_activity]["participants"]

    def test_multiple_signups_and_removals(self, client):
        """Test multiple signups and removals in sequence."""
        activity = "Soccer Team"
        emails = ["test1@mergington.edu", "test2@mergington.edu", "test3@mergington.edu"]
        
        # Sign up all
        for email in emails:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify all signed up
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        for email in emails:
            assert email in participants
        
        # Remove all
        for email in emails:
            response = client.delete(
                f"/activities/{activity}/participants/{email}"
            )
            assert response.status_code == 200
        
        # Verify all removed
        response = client.get("/activities")
        participants = response.json()[activity]["participants"]
        for email in emails:
            assert email not in participants
