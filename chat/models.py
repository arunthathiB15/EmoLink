from datetime import datetime
from django.db import models
import django.utils.timezone
from django.contrib.auth import get_user_model  # Use this for custom user models

User = get_user_model()  # Dynamically fetch the User model

class ChatUserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    gender = models.CharField(max_length=10)
    profession = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    dob = models.DateField()

    def __str__(self):
        return self.user.username

class ChatUserPreferences(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    fav_movie_genres = models.TextField()
    fav_music_albums = models.TextField()
    food_preferences = models.TextField()
    hobbies = models.TextField()

    def __str__(self):
        return f"Preferences of {self.user.username}"

class ChatHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Added user field
    user_message = models.TextField()
    bot_response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat by {self.user.username} at {self.timestamp}"
