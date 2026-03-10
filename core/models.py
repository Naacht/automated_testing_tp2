from django.contrib.auth.models import User
from django.db import models


# Notre modèle d'utilisateur
class BookUser(models.Model):
    # Le modèle User built-in for authentification
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # On n'hérite pas du modèle en le super-chargeant:
    # On créerait un super objet avec plein de rôle
    #
    # Là, il y a le Django User pour gérer l'authentification
    # Et noter BookUser pour gérer toutes les informations qu'on veut
    # enregistrer sur l'utilisateur

    is_company = models.BooleanField(default=False)

    @property
    def name(self):
        return self.user.username

    @property
    def email(self):
        return self.user.email

class Theater(models.Model):
    name = models.CharField(max_length=150)
    address = models.CharField(max_length=255)

    owner = models.ForeignKey('BookUser', on_delete=models.CASCADE, related_name='theaters')

    def __str__(self):
        return f"{self.name} ({self.address})"

class Movie(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    duration_minutes = models.IntegerField(default=120)

    def __str__(self):
        return self.title
    
class MovieSession(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='sessions')
    theater = models.ForeignKey(Theater, on_delete=models.CASCADE, related_name='sessions')
    start_time = models.DateTimeField()

    def __str__(self):
        return f"{self.movie.title} at {self.theater.name} on {self.start_time}"