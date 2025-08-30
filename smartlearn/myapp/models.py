from django.db import models

class StudentLogin(models.Model):
    full_name = models.CharField(max_length=255)
    institution = models.CharField(max_length=255)
    stream = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=255)
    score = models.CharField(max_length=255)  
    learningstyle = models.CharField(max_length=100)  

    def __str__(self):
        return self.username


class Module(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(max_length=255)
    content = models.FileField(upload_to='modules/')  
    content_type = models.CharField(max_length=255,default="text")
    learningstyle = models.CharField(max_length=100)
    visual_link = models.URLField(max_length=500, blank=True, null=True)  

    def __str__(self):
        return self.title
    

class AccessModule(models.Model):
    username = models.CharField(max_length=100)
    quiz = models.CharField(max_length=100)
    score = models.IntegerField()
    learningstyle = models.CharField(max_length=50)
    flag = models.BooleanField()

    class Meta:
        unique_together = ('username', 'quiz')  # Ensures the combination is unique
