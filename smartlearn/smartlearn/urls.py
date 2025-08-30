"""
URL configuration for smartlearn project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myapp.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',login_page,name="login_page"),
    path('login_page/',login_page,name="login_page"),
    path('signup_page/',signup_page,name='signup_page'),
    path('signup/',signup,name='signup'),
    path('index/',index,name='index'),
    path('index_t/',index_t,name='index_t'),
    path('login/',login,name='login'),
    path('quick/',quick,name='quick'),
    path('quiz_prime/',quiz_prime,name='quiz_prime'),
    path('quiz/',quiz,name='quiz'),
    path('teacher_login',teacher_login,name='teacher_login'),
    path('module_upload/',module_upload,name='module_upload'),
    path('upload_module/',upload_module,name='upload_module'),
    path('study_material/',study_material,name='study_material'),
    path('submit_score/',submit_score,name='submit_score'),
    path('signout/',signout,name='signout'),
    path('leaderboard_view/',leaderboard_view,name='leaderboard_view'),
    path('dashboard/',dashboard,name='dashboard'),
    path('leaderboard_s/',leaderboard_s,name='leaderboard_s'),
    path("verify_student_username/", verify_student_username, name="verify_student_username"),
    path("update_student_password/", update_student_password, name="update_student_password"),
]
