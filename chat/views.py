from django.shortcuts import render , redirect
from django.contrib.auth.models import User
from django.contrib import messages
from .models import ChatUserProfile, ChatUserPreferences
from django.contrib.auth.hashers import make_password
import opensmile
import numpy as np
import sounddevice as sd
import librosa
import tempfile
import wavio
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages # type: ignore
import json
import speech_recognition as sr
import pyttsx3  # <-- Add this import
import opensmile
import numpy as np
import pandas as pd
import sounddevice as sd
import tempfile
import wavio
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import re
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

df = pd.read_csv("text_emotion_dataset.csv")

# Check the first few rows
print(df.head())

def clean_text(text):
    text = text.lower()  # Convert to lowercase
    text = re.sub(r"http\S+|www\S+|https\S+", '', text)  # Remove URLs
    text = re.sub(r'\@w+|\#','', text)  # Remove mentions and hashtags
    text = re.sub(r'[^\w\s]', '', text)  # Remove punctuation
    return text

df['clean_text'] = df['Text'].apply(clean_text)

vectorizer = TfidfVectorizer(max_features=5000)  # Convert text into numerical vectors
X = vectorizer.fit_transform(df['clean_text']).toarray()  # Features
y = df['Emotion']  # Labels

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train the model
model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)

# Predict on test data
y_pred = model.predict(X_test)

# Evaluate accuracy
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

def predict_emotion(text):
    text = clean_text(text)  # Preprocess input text
    text_vectorized = vectorizer.transform([text]).toarray()  # Convert to TF-IDF
    predicted_emotion = model.predict(text_vectorized)[0]  # Predict
    return predicted_emotion


def analyze_audio(audio_file):
    print("IN ANALYZE AUDIO")
    smile = opensmile.Smile(
        feature_set=opensmile.FeatureSet.eGeMAPSv02,
        feature_level=opensmile.FeatureLevel.Functionals
    )
    
    features = smile.process_file(audio_file)
    
    loudness = features['mfcc1_sma3_stddevNorm'].values[0] if 'mfcc1_sma3_stddevNorm' in features.columns else None
    pitch = features['F0semitoneFrom27.5Hz_sma3nz_stddevNorm'].values[0] if 'F0semitoneFrom27.5Hz_sma3nz_stddevNorm' in features.columns else None
    pitch_db = 20 * np.log10(pitch + 1e-6) if pitch is not None else None
    
    csv_path = "C:/Users/ARUNTHATHI/Desktop/recmodule/Voice decibels dataset.csv"  # Ensure the correct path
    voice_data = pd.read_csv(csv_path)

    # Extract features and labels
    X = voice_data[['loudness', 'pitch']].values  # Assuming dataset has these columns
    y = voice_data['emotion'].values

    # Normalize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Split dataset into training and testing
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

    # Train SVM classifier
    svm_model = SVC(kernel='rbf', C=10, gamma='scale')
    svm_model.fit(X_train, y_train)

    new_sample = np.array([[loudness, pitch_db]], dtype=np.float32)
    new_sample_scaled = scaler.transform(new_sample)

    # Predict emotion
    predicted_emotion = svm_model.predict(new_sample_scaled)[0]
 
    if loudness is not None and pitch_db is not None:
        new_sample = np.array([[loudness, pitch_db]], dtype=np.float32)
        predicted_emotion = svm_model.predict(new_sample_scaled)[0]
        return loudness, pitch_db, predicted_emotion
    else:
        return None, None, "Error: Could not extract valid loudness or pitch."


def home(request):
    return render(request, 'home.html')

def home_reload(request):
    return render(request,'home.html')

def chatbot(request):
     return render(request, 'chatbot.html')

from django.shortcuts import render
from .models import ChatUserProfile, ChatUserPreferences

def profile(request):
    user = User.objects.get(username=request.user)  
    profile =     ChatUserProfile.objects.get(user=user)
    preferences = ChatUserPreferences.objects.get(user=user)

    print(profile.phone)
    print(profile.location)
    print(profile.dob)
    # print(profile.hobbies)

    context = {
        'user': request.user, 
        'profile': profile,
        'preferences': preferences,
        # 'recommendations': recommendations,
    }
    
    return render(request, 'profile.html', context)

def contact(request):
    return render(request, 'contact.html')

def base(request):
    return render(request,'base.html')

def bert(request):
    return render(request, 'bert.html')

def rec(request):
    return render(request, 'rec.html')

from django.shortcuts import render

def login_register(request):
    return render(request, 'auth/login.html') 

# def login_view(request):
#     email=None
#     if request.method == 'POST':
#         email = request.POST.get('email')
#         password = request.POST.get('password')
#         print(password)
#         user = authenticate(request, username=email, password=password)
#         print("User",user)
#         if user is not None:
#             print("hello")
#             login(request, user)
#         next_url = request.GET.get("next") or request.POST.get("next")
#         return redirect(next_url if next_url else "chatbot_api")   # Redirect to home/dashboard after login
#     else:
#         messages.error(request, "Invalid username or password")
#     return render(request, 'auth/login.html', {'error': 'Invalid username or password'})

from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render, redirect
def login_view(request):
    email = None
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        print(f"Debug: Trying to authenticate with Email: {email}, Password: {password}")

        user = authenticate(request, username=email, password=password)  # Authenticate using custom backend

        print(f"Debug: Authenticated User: {user}")

        if user is not None:
            login(request, user)
            next_url = request.GET.get("next") or request.POST.get("next")
            return redirect(next_url if next_url else "chatbot_api")  # Redirect after login
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'auth/login.html', {'error': 'Invalid username or password'})


from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password

User = get_user_model()  # Get custom User model if it exists

def register_user(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        gender = request.POST.get('gender')
        profession = request.POST.get('profession')
        location = request.POST.get('location')
        dob = request.POST.get('dob')

        # Preferences
        fav_movie_genres = request.POST.get('fav_movie_genres')
        fav_music_albums = request.POST.get('fav_music_albums')
        food_preferences = request.POST.get('food_preferences')
        hobbies = request.POST.get('hobbies')

        # Check if user already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('register')

        # Create User using Django's built-in method (Automatically hashes password)
        user = User.objects.create_user(username=name, email=email, password=password)

        # Create User Profile
        ChatUserProfile.objects.create(
            user=user,
            phone=phone,
            gender=gender,
            profession=profession,
            location=location,
            dob=dob  # Ensure dob is in correct format
        )

        # Create User Preferences
        ChatUserPreferences.objects.create(
            user=user,
            fav_movie_genres=fav_movie_genres,
            fav_music_albums=fav_music_albums,
            food_preferences=food_preferences,
            hobbies=hobbies
        )

        messages.success(request, "Registration successful! Please log in.")
        return redirect('login')

    return render(request, 'auth/login.html')

# Load datasets
movie_df = pd.read_csv("c:/Users/ARUNTHATHI/Desktop/project/EmoLink/chat/moviedatabase_2000fixed.csv")
food_df = pd.read_csv("C:/Users/ARUNTHATHI/Desktop/project/EmoLink/chat/fooddatabasefinal.csv")
song_df = pd.read_csv("C:/Users/ARUNTHATHI/Desktop/project/EmoLink/chat/musicdataset_2000_finalds.csv")

# TF-IDF Vectorizers
vectorizer_movie = TfidfVectorizer()
vectorizer_food = TfidfVectorizer()
vectorizer_music = TfidfVectorizer()

X_movie = vectorizer_movie.fit_transform(movie_df["Emotion"].fillna(''))
X_food = vectorizer_food.fit_transform(food_df["Recommended Emotion"].fillna(''))
X_music = vectorizer_music.fit_transform(song_df["Emotion"].fillna(''))

# Function to recommend movies
def recommend_movies(emotion):
    emotion_vec = vectorizer_movie.transform([emotion])
    similarities = cosine_similarity(emotion_vec, X_movie).flatten()
    movie_df["Similarity"] = similarities
    recommendations = movie_df.sort_values(by="Similarity", ascending=False).head(5)
    return recommendations[["Title", "Genre", "Director", "Year"]].to_dict(orient="records")

# Function to recommend food
def recommend_food(emotion):
    emotion_vec = vectorizer_food.transform([emotion])
    similarities = cosine_similarity(emotion_vec, X_food).flatten()
    food_df["Similarity"] = similarities
    recommendations = food_df.sort_values(by="Similarity", ascending=False).head(5)
    return recommendations[["Food Name", "Cuisine", "Main Ingredients", "Calories", "Best Eaten During", "Taste Profile"]].to_dict(orient="records")

# Function to recommend songs
def recommend_songs(emotion):
    emotion_vec = vectorizer_music.transform([emotion])
    similarities = cosine_similarity(emotion_vec, X_music).flatten()
    song_df["Similarity"] = similarities

    filtered_songs = song_df.sort_values(by="Similarity", ascending=False).head(10)
    filtered_songs["Mood Score"] = (filtered_songs["energy"] * 0.4) + (filtered_songs["valence"] * 0.6)
    recommendations = filtered_songs.sort_values(by="Mood Score", ascending=False).head(5)

    return recommendations[["track_name", "artist", "album", "danceability", "tempo"]].to_dict(orient="records")
# Speech Recognition
def recognize_speech(use_voice):
    # recognizer = sr.Recognizer()
    # with sr.Microphone() as source:
    #     print("Listening...")
    #     recognizer.adjust_for_ambient_noise(source)
    #     audio = recognizer.listen(source)
    audio=use_voice

    try:
        # Save the audio to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
            temp_filename = temp_audio.name
            wav_data = np.frombuffer(audio.get_wav_data(), dtype=np.int16)  # Convert bytes to int16
            wavio.write(temp_filename, wav_data, 44100, sampwidth=2)

        print(f"Saved audio to {temp_filename}")
        loudness, pitch_db, emotion = analyze_audio(temp_filename)
        response = {
            "Loudness": loudness,
            "Pitch (dB)": pitch_db,
            "Predicted Emotion": emotion
        }
        print(response)

        # Convert speech to text
        # text = recognizer.recognize_google(audio).lower()
        return  temp_filename  # Return both text and filename

    except sr.UnknownValueError:
        return "Sorry, I couldn't understand that.", None
    except sr.RequestError:
        return "Speech recognition service is unavailable.", None


# Text-to-Speech
def speak_text(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()



# # Load dataset
# csv_path = "C:/Users/ARUNTHATHI/Desktop/recmodule/Voice decibels dataset.csv"  # Ensure the correct path
# voice_data = pd.read_csv(csv_path)

# # Extract features and labels
# X = voice_data[['loudness', 'pitch']].values  # Assuming dataset has these columns
# y = voice_data['emotion'].values

# # Normalize features
# scaler = StandardScaler()
# X_scaled = scaler.fit_transform(X)

# # Split dataset into training and testing
# X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# # Train SVM classifier
# svm_model = SVC(kernel='rbf', C=10, gamma='scale')
# svm_model.fit(X_train, y_train)

# # Function to record audio from microphone
# def record_audio(duration=5, sample_rate=44100):
#     print("Recording... Speak now 🎤")
#     audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
#     sd.wait()
#     print("Recording finished.")
    
#     temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
#     wavio.write(temp_wav.name, audio, sample_rate, sampwidth=2)
    
#     return temp_wav.name

# # Initialize OpenSmile for feature extraction
# smile = opensmile.Smile(
#     feature_set=opensmile.FeatureSet.eGeMAPSv02,
#     feature_level=opensmile.FeatureLevel.Functionals
# )

# # Record audio
# audio_file = record_audio()

# # Extract features using OpenSmile
# features = smile.process_file(audio_file)

# # Extract Loudness
# loudness = features['mfcc1_sma3_stddevNorm'].values[0] if 'mfcc1_sma3_stddevNorm' in features.columns else None

# # Extract Pitch and Convert to dB
# pitch = features['F0semitoneFrom27.5Hz_sma3nz_stddevNorm'].values[0] if 'F0semitoneFrom27.5Hz_sma3nz_stddevNorm' in features.columns else None
# pitch_db = 20 * np.log10(pitch + 1e-6) if pitch is not None else None

# # Validate extracted features
# if loudness is None or pitch_db is None:
#     print("Error: Could not extract valid loudness or pitch from the audio.")
#     exit()

# # Normalize new input using the same scaler
# new_sample = np.array([[loudness, pitch_db]], dtype=np.float32)
# new_sample_scaled = scaler.transform(new_sample)

# # Predict emotion
# predicted_emotion = svm_model.predict(new_sample_scaled)[0]

# # Print results
# print(f"Loudness: {loudness}, Pitch (dB): {pitch_db}")

@csrf_exempt
# Django chatbot view
def chatbot(request):
    if request.method == "POST":
        user_input = request.POST.get("message", "").lower()
        # use_voice = request.POST.get("voice", "false") == "true"
        # user_input1, temp_filename = recognize_speech()
        # loudness, pitch_db, emotion = analyze_audio(temp_filename)
        # response = {
        #         "Loudness": loudness,
        #         "Pitch (dB)": pitch_db,
        #         "Predicted Emotion": emotion
        #     }
            # response = {
            #     "Loudness": loudness,
            #     "Pitch (dB)": pitch_db,
            #     "Predicted Emotion": emotion
            # }
            # print(response)
        # # print(user_input)
        # use_voice = request.POST.get("voice", "false") == "true"

        # temp_filename = None
        # if use_voice:
        #     user_input= recognize_speech(use_voice)
            # print("Voice Input:", user_input)
            # print("Stored at:", temp_filename)
            
            # print("In voice",user_input)
        # if temp_filename:
        #     loudness, pitch_db, emotion = analyze_audio(temp_filename)
        #     response = {
        #         "Loudness": loudness,
        #         "Pitch (dB)": pitch_db,
        #         "Predicted Emotion": emotion
        #     }
        #     print(response)
        wants_movie = "movie" in user_input
        wants_food = "food" in user_input
        wants_song = "song" in user_input

        user_emotion = user_input  # Can improve with NLP for better emotion detection
        print(user_emotion)
        response = ""

        if wants_movie:
            movies = recommend_movies(user_emotion)
            response += "**🎬 Movie Recommendations:**\n"
            for m in movies:
                response += f"- **{m['Title']}** ({m['Year']}), Genre: {m['Genre']}\n"

        if wants_food:
            food = recommend_food(user_emotion)
            response += "\n**🍔 Food Recommendations:**\n"
            for f in food:
                response += f"- **{f['Food Name']}** ({f['Cuisine']}), {f['Taste Profile']} ({f['Calories']} kcal)\n"

        if wants_song:
            songs = recommend_songs(user_emotion)
            response += "\n**🎵 Song Recommendations:**\n"
            for s in songs:
                response += f"- **{s['track_name']}** by {s['artist']} ({s['album']}), Tempo: {s['tempo']} BPM\n"

        if not response:
            response = "Emotion is detected. What recommendation you want (movie/food/song)."

        if response=="hello":
            response = "Hi there! How can I help you today?"
        # if use_voice:
        #     speak_text(response)

        return JsonResponse({"response": response})

    return render(request, "chatbot.html")