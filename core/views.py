from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.shortcuts import render
from django.http import JsonResponse
import json
from django.utils.dateparse import parse_datetime

from core import models
from external_apis import mk2

def create_user(request):
    if request.method == "POST":
        data = json.loads(request.body)
        
        if not data.get("email"):
            return JsonResponse({"error": "Email required"}, status=400)

        
        # For authentification, using Django's built-in User
        user = models.User.objects.create_user(
            username=data['name'],
            email=data['email'],
            password=data['password']
        )
        user.save()

        # Récupération is_company
        is_company = data.get("is_company", False)
        
        # Creating our BookUser model, saving what we want to know on user
        book_user = models.BookUser(user=user, is_company=is_company)
        book_user.save()

        return JsonResponse({
            "username": book_user.name,
            "email": book_user.email,
            "id": book_user.id,
            "is_company": book_user.is_company,
        }, status=201)


def get_user(request):
    user_id = request.GET.get('id')
    if not user_id:
        return JsonResponse({'error':'id required'}, status=400)
    try:
        user = models.BookUser.objects.get(pk=user_id)
        return JsonResponse({
            "username": user.name,
            "email": user.email,
            "id": user.id,
            "is_company": user.is_company,
        })
    except models.BookUser.DoesNotExist:
        return JsonResponse({'error':'not found'}, status=404)


def get_my_profile(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to see your profile"},
            status=403,
        )

    # For Django's built-in User to our BookUser
    user = request.user.bookuser

    return JsonResponse({
        "username": user.name,
        "email": user.email,
        "id": user.id,
        "is_company": user.is_company,
    })


def login_view(request):
    data = json.loads(request.body)
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return Response(
            {"detail": "Username and password are required."}, status=400
        )

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        return JsonResponse({"message": "Login successful"})
    else:
        return JsonResponse({"detail": "Invalid credentials"}, status=401)


def book_movie(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to book a seat"},
            status=403,
        )

    if request.method == "POST":
        data = json.loads(request.body)

        return JsonResponse(
            mk2.book_seat(
                theater_name="MK2 Gambetta",
                movie_name=data["movie_name"],
                date=data["date"],
            )
        )
    
def create_theater(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated"},
            status=403,
        )
    
    try:
        book_user = request.user.bookuser
    except models.BookUser.DoesNotExist:
        return JsonResponse(
            {"error": "User profile not found"},
            status=404,
        )
    
    if not book_user.is_company:
        return JsonResponse(
            {"error": "Only companies can create theaters"},
            status=403,
        )
    
    if request.method == "POST":
        data = json.loads(request.body)

    if not data.get("name") or not data.get("address"):
        return JsonResponse(
            {"error": "Name and address are required"},
            status=400
        )
    
    theater = models.Theater.objects.create(
        name=data["name"],
        address=data["address"],
        owner=book_user
    )

    return JsonResponse({
        "id": theater.id,
        "name": theater.name,
        "address": theater.address,
    }, status=201)

    return JsonResponse ({"error" : "Method not allowed"}, status=405)


def create_session(request):
    # 1. Sécurité : Vérifier authentification et droits
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated"}, 
            status=403)
        
    try:
        book_user = request.user.bookuser
    except models.BookUser.DoesNotExist:
        return JsonResponse(
            {"error": "User profile not found"}, status=404)
        
    if not book_user.is_company:
        return JsonResponse({"error": "Only companies can create sessions"}, status=403)
        
    # 2. Traitement de la requête POST
    if request.method == "POST":
        data = json.loads(request.body)
        
        movie_id = data.get("movie_id")
        theater_id = data.get("theater_id")
        start_time_str = data.get("start_time")
        
        if not all([movie_id, theater_id, start_time_str]):
            return JsonResponse({"error": "movie_id, theater_id and start_time are required"}, status=400)
            
        try:
            # Récupérer les objets depuis la BDD
            movie = models.Movie.objects.get(id=movie_id)
            theater = models.Theater.objects.get(id=theater_id)
            
            # Vérifier que le manager crée une séance dans SA propre salle
            if theater.owner != book_user:
                return JsonResponse({"error": "You don't own this theater"}, status=403)
                
            # Parser la date
            start_time = parse_datetime(start_time_str)
            if not start_time:
                return JsonResponse({"error": "Invalid date format"}, status=400)
                
            # Créer la séance
            session = models.MovieSession.objects.create(
                movie=movie,
                theater=theater,
                start_time=start_time
            )
            
            # Réponse attendue par le test
            return JsonResponse({
                "id": session.id,
                "movie_title": session.movie.title,
                "theater_name": session.theater.name,
                "start_time": session.start_time.isoformat()
            }, status=201)
            
        except models.Movie.DoesNotExist:
            return JsonResponse({"error": "Movie not found"}, status=404)
        except models.Theater.DoesNotExist:
            return JsonResponse({"error": "Theater not found"}, status=404)
            
    return JsonResponse({"error": "Method not allowed"}, status=405)

def list_movies(request):
    if request.method == "GET":
        movies = models.Movie.objects.all()
        
        movies_data = []
        for movie in movies:
            sessions = models.MovieSession.objects.filter(movie=movie)
            
            sessions_data = []
            for session in sessions:
                sessions_data.append({
                    "id": session.id,
                    "theater_name": session.theater.name,
                    "start_time": session.start_time.isoformat()
                })
                
            movies_data.append({
                "id": movie.id,
                "title": movie.title,
                "description": movie.description,
                "duration_minutes": movie.duration_minutes,
                "sessions": sessions_data
            })
            
        return JsonResponse({"movies": movies_data}, status=200)
        
    return JsonResponse({"error": "Method not allowed"}, status=405)

def book_movie(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Must be authenticated to book a seat"}, status=403)

    if request.method == "POST":
        data = json.loads(request.body)
        
        theater_id = data.get("theater_id")
        movie_name = data.get("movie_name")
        date = data.get("date")

        try:
            theater = models.Theater.objects.get(id=theater_id)
            theater_name = theater.name
        except models.Theater.DoesNotExist:

            theater_name = "MK2 Gambetta"

        name_upper = theater_name.upper()

        if "MK2" in name_upper:
            api_response = mk2.book_seat(
                theater_name=theater_name,
                movie_name=movie_name,
                date=date,
        )
            
        elif "UGC" in name_upper:
            api_response = ugc.reserve_ugc_seat(
                cinema_location=theater.name,
                datetime_str=date
        )
            
        elif "GAUMONT" in name_upper:
            payload = {
                "cinema": theater_name,
                "film": movie_name,
                "time": date
            }
            api_response = gaumont.make_gaumont_booking(payload)

        else:
            return JsonResponse({"error": "Provider not supported"}, status=400)

        return JsonResponse(api_response, status=200)

    return JsonResponse({"error": "Method not allowed"}, status=405)

