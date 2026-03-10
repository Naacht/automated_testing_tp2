import pytest

from core.tests.fixtures import user_company

@pytest.mark.django_db
def test_create_theater(user_company):

    # Given
    theater_payload = {
        "name": "UGC Les Halles",
        "address": "Forum des Halles, Paris",
    }
    
    # When
    response = user_company.client.post(
        "/core/theater/create/",
        theater_payload,
        content_type="application/json",
    )
    
    # Then
    assert response.status_code == 201
    created_theater = response.json()
    assert "id" in created_theater
    assert created_theater["name"] == "UGC Les Halles"
    assert created_theater["address"] == "Forum des Halles, Paris"
