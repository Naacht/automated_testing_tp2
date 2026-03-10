import pytest
import json
from django.utils import timezone
from datetime import timedelta
from core import models

# N'oublie pas l'import de ta fixture (ajuste si besoin selon la méthode que tu as gardée)
from core.tests.fixtures import user_company 

@pytest.mark.django_db
def test_create_movie_session(user_company):
    # Given
    movie = models.Movie.objects.create(title="Inception", duration_minutes=148)
    
    theater = models.Theater.objects.create(
        name="UGC Les Halles", 
        address="Paris", 
        owner=user_company
    )

    session_time = timezone.now() + timedelta(days=1)
    
    session_payload = {
        "movie_id": movie.id,
        "theater_id": theater.id,
        "start_time": session_time.isoformat()
    }

    # When
    response = user_company.client.post(
        "/core/session/create/",
        json.dumps(session_payload),
        content_type="application/json",
    )

    # Then
    assert response.status_code == 201
    created_session = response.json()
    assert "id" in created_session
    assert created_session["movie_title"] == "Inception"
    assert created_session["theater_name"] == "UGC Les Halles"
