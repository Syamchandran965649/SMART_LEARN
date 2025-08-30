import json
from django.db import IntegrityError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from myapp.models import *
import json
from django.http import FileResponse
from gtts import gTTS
from io import BytesIO
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import pickle
from django.contrib.sessions.models import Session
from django.conf import settings
import os
from myapp.models import *
import logging
logger = logging.getLogger(__name__)

# Create your views here.
def login_page(request):
    return render(request,'login.html')


def signup_page(request):
    return render(request,'signup.html')

def quiz_prime(request):
    return render(request,'quiz_prime.html')


def signup(request):
    if request.method == 'POST':
      
        full_name = request.POST.get('full_name')
        print(full_name)
        institution = request.POST.get('institution')
        print(institution)
        stream = request.POST.get('stream')
        print(stream)
        email = request.POST.get('email')
        print(email)
        phone = request.POST.get('phone')
        print(phone)
        username = request.POST.get('username')
        print(username)
        password = request.POST.get('password')
        print(password)


        if full_name and institution and stream and email and phone and username and password:
            
            request.session['signup_data'] = {
                'full_name': full_name,
                'institution': institution,
                'stream': stream,
                'email': email,
                'phone': phone,
                'username': username,
                'password': password,
            }

            session_data = request.session.get('signup_data', {})
            print(session_data)
           
            return render(request, 'quiz_prime.html')
        else:
            
            return HttpResponse(f"<script>alert('Fill up all fields!');window.location.href='/signup/';</script>")
  
    return render(request, 'signup.html')




@csrf_exempt
def quiz(request):
    if request.method == 'POST':
        try:
            # Load the saved model and label encoder
            with open('myapp/static/utils/r_f_model.pkl', 'rb') as model_file:
                model = pickle.load(model_file)

            with open('myapp/static/utils/label_encoder.pkl', 'rb') as encoder_file:
                label_encoder_loaded = pickle.load(encoder_file)

            # Parse the incoming request data
            data = json.loads(request.body)
            print(f"Received data: {data}") 
            score = data.get('score')
            time_spent = data.get('timeSpent')

            print(f"Score: {score}, Time Spent: {time_spent}")

            # Use the model to make a prediction
            input_data = [[score, time_spent]]
            predictions = model.predict(input_data)

            predicted_learning_style = label_encoder_loaded.inverse_transform(predictions)

            print(f"Predicted Learning Style: {predicted_learning_style[0]}")

            # Retrieve the user data from the session
            session_data = request.session.get('signup_data', {})
            print(f"Session data: {session_data}")  
            if session_data:
                full_name = session_data.get('full_name')
                institution = session_data.get('institution')
                stream = session_data.get('stream')
                email = session_data.get('email')
                phone = session_data.get('phone')
                username = session_data.get('username')
                password = session_data.get('password')

                student = StudentLogin(
                    full_name=full_name,
                    institution=institution,
                    stream=stream,
                    email=email,
                    phone=phone,
                    username=username,
                    password=password,
                    score=score,
                    learningstyle=predicted_learning_style[0] 
                )
                student.save()

            return JsonResponse({"success": True})

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON received"}, status=400)
        except Exception as e:
            print(f"Error occurred: {e}")
            return JsonResponse({"error": "An error occurred while processing the request."}, status=500)



def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        try:
            student = StudentLogin.objects.get(username=username)

            if student.password == password: 
               request.session['username']=username
               return HttpResponse(f"<script>alert('Login sucessfully!');window.location.href='/index/';</script>")
               
            else:
                return HttpResponse(f"<script>alert('Incorrect Password!');window.location.href='/login_page/';</script>")
        except StudentLogin.DoesNotExist:
            return HttpResponse(f"<script>alert('username is not existing!');window.location.href='/login_page/';</script>")

    return render(request, 'login.html')



def index(request):
    username = request.session.get('username')
    if not username:
        return HttpResponse("<script>alert('Please login first!');window.location.href='/login_page/';</script>")
    return render(request, 'index.html', {'username': username})


def quick(request):
    # Get the username from the session
    username = request.session.get('username')

    if not username:
        return HttpResponse(f"<script>alert('Session expired! Please log in again.');window.location.href='/login_page/';</script>")

    try:
        # Fetch AccessModule entries for the user
        access_modules = AccessModule.objects.filter(username=username)

        # Initialize flags for quiz1, quiz2, and quiz3
        quiz_flags = {'quiz1': False, 'quiz2': False, 'quiz3': False}

        # Check flags for each quiz
        for access_module in access_modules:
            quiz_id = access_module.quiz  
            flag = access_module.flag    
            if flag == 1 and quiz_id in quiz_flags:
                quiz_flags[quiz_id] = True

        # Logic to render the next quiz template based on flags
        if quiz_flags['quiz2']:
            return render(request, 'quick3.html')  # Render quiz2 template if quiz1 flag is 1
        elif quiz_flags['quiz1']:
            return render(request, 'quick2.html')  # Render quiz3 template if quiz2 flag is 1
        else:
            return render(request, 'quick1.html')  # Default to quiz1 if no flags are 1

    except AccessModule.DoesNotExist:
        return HttpResponse(f"<script>alert('No access modules found for this user!');window.location.href='/login_page/';</script>")

def index_t(request):
    return render (request,'index_t.html')


def teacher_login(request):
    if request.method == 'POST':
        # Get the submitted username and password
        username = request.POST.get('username_teacher')
        password = request.POST.get('password_teacher')

        # Check if the username and password match the correct ones
        if username == 'Teacher' and password == 'Teacher@123':
            # Render the teacher page if the credentials are correct
            return render(request, 'index_t.html')
        else:
          
            return HttpResponse(f"<script>alert('invalid credentials');window.location.href='/login_page/';</script>")

    return render(request, 'login.html')



def module_upload(request):

    return render(request,"module_upload.html")




def upload_module(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        print(title)
        description = request.POST.get('description')
        print(description)
        learningstyle = request.POST.get('learningstyle')
        print(learningstyle)
        visual_link = request.POST.get('visual_link', '')
        print(visual_link)
        
        # Handle the uploaded file
        content = request.FILES.get('content')  # Get the file uploaded in the form

        if title and description and content and learningstyle:
            # Create a new Module instance and save it to the database
            module = Module(
                title=title,
                description=description,
                content=content,
                content_type="text",
                learningstyle=learningstyle,
                visual_link=visual_link
                
            )
            module.save()  # Save the module to the database
            
            return HttpResponse(f"<script>alert('Module upload sucessfully');window.location.href='/module_upload/';</script>")

        else:
            return HttpResponse("Error: Missing data", status=400)
    
    return render(request, 'module_upload.html') 



def study_material(request):
    username = request.session.get('username')

    if not username:
        return HttpResponse(f"<script>alert('Session expired! Please log in again.');window.location.href='/login_page/';</script>")

    try:
        student = StudentLogin.objects.get(username=username)

        # Fetch all modules with text content
        modules = Module.objects.filter(content_type='text')

        # Check AccessModule for quiz1 and quiz2 flags
        try:
            
            access_module_quiz2 = AccessModule.objects.get(username=username, quiz='quiz1')
            access_module_quiz3 = AccessModule.objects.get(username=username, quiz='quiz2')

            render_module_2 = access_module_quiz2.flag == 1  
            render_module_3 = access_module_quiz3.flag == 1 
        except AccessModule.DoesNotExist:
            render_module_2 = render_module_3 = False  # If no entry for quiz, don't render

        # Path to store audio files
        audio_dir_path = os.path.join(settings.BASE_DIR, 'myapp', 'static', 'audio')

        for module in modules:
            # Skip rendering modules that don't have the flag set to 1
            if (module.id == 2 and not render_module_2) or (module.id == 3 and not render_module_3):
                continue  # Skip this module if flag is not set to 1

            # Set audio file paths only for valid modules based on the quiz flag
            if module.id == 1:
                # Use pre-existing audio for module_1 for all styles
                module.audio_file_url = f"/static/audio/module_1.mp3"
            elif module.id == 2 and render_module_2:
                # If flag is 1 for quiz1, render module_2 content (audio)
                module.audio_file_url = f"/static/audio/module_2.mp3"
            elif module.id == 3 and render_module_3:
                # If flag is 1 for quiz2, render module_3 content (audio)
                module.audio_file_url = f"/static/audio/module_3.mp3"

            # Handle visual learning style (pre-existing links)
            if student.learningstyle == 'visual':
                
                module.visual_link = module.visual_link

        return render(request, 'study_material.html', {
            'modules': modules,
            'learning_style': student.learningstyle,
            'render_module_2': render_module_2,  
            'render_module_3': render_module_3,  
        })

    except StudentLogin.DoesNotExist:
        return HttpResponse(f"<script>alert('User does not exist! Please log in again.');window.location.href='/login_page/';</script>")

@csrf_exempt  
def submit_score(request):
    if request.method == "POST":
        try:
            logger.debug("Received POST request to /submit_score/")

            # Log raw request body
            logger.debug("Request Body: %s", request.body.decode())

            # Parse incoming JSON data
            data = json.loads(request.body)
            logger.debug("Parsed Data: %s", data)

            score = data.get("score", 0)  # Default to 0 if score is not provided
            quiz_name = data.get("quiz", "Unnamed Quiz")  # Fetch quiz name or default

            # Fetch username from session
            username = request.session.get('username')  # Ensure session has 'username'
            if not username:
                logger.error("Session does not contain 'username'")
                return JsonResponse({"status": "error", "message": "User not logged in"}, status=401)

            logger.debug("Username from session: %s", username)

            # Fetch learning style from StudentLogin table
            try:
                student = StudentLogin.objects.get(username=username)
                learning_style = student.learningstyle
                logger.debug("Learning Style: %s", learning_style)
            except ObjectDoesNotExist:
                logger.error("Student not found for username: %s", username)
                return JsonResponse({"status": "error", "message": "Student not found"}, status=404)

            # Determine flag value based on score
            flag_value = True if score > 30 else False
            logger.debug("Flag Value: %s", flag_value)

            # Check if the record already exists
            access_module = AccessModule.objects.filter(username=username, quiz=quiz_name).first()

            if access_module:
                # Update the existing record
                access_module.score = score
                access_module.learningstyle = learning_style
                access_module.flag = flag_value
                access_module.save()
                logger.debug("Existing record updated")
            else:
                # Create a new record if it doesn't exist
                AccessModule.objects.create(
                    username=username,
                    quiz=quiz_name,
                    score=score,
                    learningstyle=learning_style,
                    flag=flag_value
                )
                logger.debug("New record created")

            # Return success response
            return JsonResponse({
                "status": "success",
                "message": "Score submitted successfully",
                "username": username,
                "quiz": quiz_name,
                "score": score,
                "learningstyle": learning_style,
                "flag": flag_value  
            })
        
        except json.JSONDecodeError as e:
            logger.error("JSON Decode Error: %s", str(e))
            return JsonResponse({"status": "error", "message": "Invalid JSON format"}, status=400)
        except Exception as e:
            logger.error("Unhandled exception: %s", str(e))
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    else:
        logger.warning("Invalid request method: %s", request.method)
        return JsonResponse({"status": "error", "message": "Invalid request method"}, status=405)


def signout(request):
    if 'username' in request.session:
        del request.session['username']  
    request.session.flush()  
    return redirect('login')


from django.db.models import Avg
from django.shortcuts import render
from .models import AccessModule  # Ensure AccessModule contains 'username', 'quiz_name', and 'score' fields

def leaderboard_view(request):
    modules = []  

    # Aggregate average scores per user across all quizzes
    leaderboard = (
        AccessModule.objects.values('username')  # Group by student name
        .annotate(avg_score=Avg('score'))  # Calculate average score across quizzes
        .order_by('-avg_score')[:10]  # Get top 10 students by avg score
    )

    # Fetch quizzes attempted by each user
    for entry in leaderboard:
        quizzes = AccessModule.objects.filter(username=entry['username']).values_list('quiz', flat=True)
        entry['quizzes'] = ', '.join(set(quizzes))  # Store unique quiz names as a string

    return render(request, 'leaderboard.html', {
        'modules': modules,
        'leaderboard': leaderboard,
        'learning_style': request.GET.get('learning_style', 'text')  # Example
    })


def leaderboard_s(request):
    modules = []  

    # Aggregate average scores per user across all quizzes
    leaderboard = (
        AccessModule.objects.values('username')  # Group by student name
        .annotate(avg_score=Avg('score'))  # Calculate average score across quizzes
        .order_by('-avg_score')[:10]  # Get top 10 students by avg score
    )

    # Fetch quizzes attempted by each user
    for entry in leaderboard:
        quizzes = AccessModule.objects.filter(username=entry['username']).values_list('quiz', flat=True)
        entry['quizzes'] = ', '.join(set(quizzes))  # Store unique quiz names as a string

    return render(request, 'leaderboard_s.html', {
        'modules': modules,
        'leaderboard': leaderboard,
        'learning_style': request.GET.get('learning_style', 'text')  # Example
    })




from django.shortcuts import render
from django.db.models import Avg, Count
from .models import StudentLogin, AccessModule, Module

def dashboard(request):
    # Count students per learning style
    learning_style_counts = StudentLogin.objects.values('learningstyle').annotate(count=Count('learningstyle'))

    # Average quiz scores per learning style
    avg_scores = AccessModule.objects.values('learningstyle').annotate(avg_score=Avg('score'))

    # Student performance trend (Average scores over time)
    quiz_scores_over_time = AccessModule.objects.values('quiz').annotate(avg_score=Avg('score')).order_by('quiz')

    # Fetch all students & modules for table display
    students = StudentLogin.objects.all()
    modules = Module.objects.all()

    context = {
        'learning_style_counts': learning_style_counts,
        'avg_scores': avg_scores,
        'quiz_scores_over_time': quiz_scores_over_time,
        'students': students,
        'modules': modules,
    }

    return render(request, 'dashboard.html', context)




def verify_student_username(request):
    username = request.GET.get("username")
    exists = StudentLogin.objects.filter(username=username).exists()
    return JsonResponse({"exists": exists})

@csrf_exempt
def update_student_password(request):
    if request.method == "POST":
        data = json.loads(request.body)
        username = data.get("username")
        new_password = data.get("new_password")
        
        try:
            student = StudentLogin.objects.get(username=username)
            student.password = new_password  # Ideally, hash password here
            student.save()
            return JsonResponse({"success": True})
        except StudentLogin.DoesNotExist:
            return JsonResponse({"success": False})
