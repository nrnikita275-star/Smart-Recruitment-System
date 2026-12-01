from django.db import models


class Candidate(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=15)
    dob = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, blank=True)
    address = models.TextField(blank=True)
    qualification = models.CharField(max_length=200, blank=True)
    skills = models.CharField(max_length=300, blank=True)
    password = models.CharField(max_length=128)
    resume = models.FileField(upload_to="resumes/", null=True, blank=True)
    profile_photo = models.ImageField(upload_to="profile_photos/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.first_name + " " + self.last_name


class Company(models.Model):
    company_name = models.CharField(max_length=200)
    hr_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    password = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


class Job(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=100, blank=True)
    salary = models.CharField(max_length=100, blank=True)
    job_type = models.CharField(max_length=50, blank=True)
    posted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, default="Applied")
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.candidate.first_name + " -> " + self.job.title


class Interview(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE)
    interview_date = models.DateField(null=True, blank=True)
    interview_time = models.TimeField(null=True, blank=True)
    mode = models.CharField(max_length=20, default="Online")
    meeting_link = models.CharField(max_length=300, blank=True)
    status = models.CharField(max_length=20, default="Scheduled")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.application.candidate.first_name + " - " + self.application.job.title




class Notification(models.Model):

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    notification_type = models.CharField(
        max_length=50
    )

    title = models.CharField(
        max_length=200
    )

    message = models.TextField()

    is_read = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.candidate.first_name + " - " + self.title