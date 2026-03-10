import pytest
from core import models
from django.utils import timezone
from datetime import timedelta
from core.tests.fixtures import user_company

@pytest.mark.django_db
def test_list_movies(client, user_company):
    movie1 = models.Movie.objects.create(title="Dune", duration_minutes=155)
    movie2 = models.Movie.objects.create(title="Avatar", duration_minutes=155)
    
    theater = models.Theater.objects.create(name="MK2", address="Paris", owner=user_company)
    
    time_tomorrow = timezone.now() + timedelta(days=1)
    
    models.MovieSession.objects.create(movie=movie1, theater=theater, start_time=time_tomorrow)
    
    response = client.get("/core/movies/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert len(data["movies"]) == 2
    
    dune_movie = next(m for m in data["movies"] if m["title"] == "Dune")
    assert len(dune_movie["sessions"]) == 1
    assert dune_movie["sessions"][0]["theater_name"] == "MK2"
