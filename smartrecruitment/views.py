from django.shortcuts import render, redirect
from django.contrib import messages

from .models import (
    Candidate,
    Company,
    Job,
    Application,
    Interview,
    Notification,
)


ADMIN_USERNAME = "nikita"
ADMIN_PASSWORD = "@kash9226"


# ---------------- NOTIFICATION HELPER ----------------

def create_notification(
    candidate,
    notification_type,
    title,
    message
):
    Notification.objects.create(
        candidate=candidate,
        notification_type=notification_type,
        title=title,
        message=message
    )


# ---------------- COMMON ----------------

def calculate_match(candidate_skills, job_text):

    if not candidate_skills or not job_text:
        return 0

    candidate_words = set(
        skill.strip().lower()
        for skill in candidate_skills.split(",")
        if skill.strip()
    )

    job_text_lower = job_text.lower()

    if not candidate_words:
        return 0

    matched = sum(
        1
        for skill in candidate_words
        if skill in job_text_lower
    )

    percent = int(
        (matched / len(candidate_words)) * 100
    )

    return min(percent, 100)


def page(request, template_name):
    return render(request, template_name)


def logout_user(request):

    request.session.flush()

    messages.success(
        request,
        "Logged out successfully."
    )

    return redirect("home")


# ---------------- CANDIDATE ----------------

def candidate_register(request):

    if request.method == "POST":

        first_name = request.POST.get("fname")
        last_name = request.POST.get("lname")
        email = request.POST.get("email")
        mobile = request.POST.get("mobile")
        dob = request.POST.get("dob")
        gender = request.POST.get("gender")
        address = request.POST.get("address")
        qualification = request.POST.get("qualification")
        skills = request.POST.get("skills")
        password = request.POST.get("password")

        if Candidate.objects.filter(
            email=email
        ).exists():

            messages.error(
                request,
                "Email already registered. Please login."
            )

            return redirect(
                "candidate_register"
            )

        Candidate.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            mobile=mobile,
            dob=dob if dob else None,
            gender=gender,
            address=address,
            qualification=qualification,
            skills=skills,
            password=password,
        )

        messages.success(
            request,
            "Registration successful! Please login."
        )

        return redirect("candidate_login")

    return render(
        request,
        "candidate_register.html"
    )


def candidate_login(request):

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        try:

            candidate = Candidate.objects.get(
                email=email,
                password=password
            )

            request.session["candidate_id"] = candidate.id
            request.session["candidate_name"] = candidate.first_name

            messages.success(
                request,
                "Login successful!"
            )

            return redirect(
                "candidate_dashboard"
            )

        except Candidate.DoesNotExist:

            messages.error(
                request,
                "Invalid email or password"
            )

            return redirect(
                "candidate_login"
            )

    return render(
        request,
        "candidate_login.html"
    )


def candidate_dashboard(request):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:
        return redirect("candidate_login")

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    applications = (
        Application.objects
        .filter(candidate=candidate)
        .order_by("-applied_at")
    )

    context = {
        "candidate": candidate,
        "applications": applications,
        "applied_count": applications.count(),
        "shortlisted_count": applications.filter(
            status="Shortlisted"
        ).count(),
        "recent_applications": applications[:5],
    }

    return render(
        request,
        "candidate_dashboard.html",
        context
    )


def applied_jobs(request):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:

        messages.error(
            request,
            "Please login as candidate first."
        )

        return redirect("candidate_login")

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    applications = (
        Application.objects
        .filter(candidate=candidate)
        .select_related(
            "job",
            "job__company"
        )
        .order_by("-applied_at")
    )

    return render(
        request,
        "applied_jobs.html",
        {
            "candidate": candidate,
            "applications": applications,
        }
    )


def candidate_profile(request):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:
        return redirect("candidate_login")

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    if request.method == "POST":

        candidate.first_name = request.POST.get(
            "first_name"
        )

        candidate.last_name = request.POST.get(
            "last_name"
        )

        candidate.mobile = request.POST.get(
            "mobile"
        )

        candidate.qualification = request.POST.get(
            "qualification"
        )

        candidate.skills = request.POST.get(
            "skills"
        )

        candidate.address = request.POST.get(
            "address"
        )

        if request.FILES.get("profile_photo"):

            candidate.profile_photo = (
                request.FILES["profile_photo"]
            )

        candidate.save()

        messages.success(
            request,
            "Profile updated successfully!"
        )

        return redirect("candidate_profile")

    return render(
        request,
        "candidate_profile.html",
        {
            "candidate": candidate
        }
    )


def upload_resume(request):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:
        return redirect("candidate_login")

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    if (
        request.method == "POST"
        and request.FILES.get("resume")
    ):

        candidate.resume = request.FILES["resume"]

        candidate.save()

        # Create real database notification
        create_notification(
            candidate,
            "resume",
            "📄 Resume Uploaded",
            "Your resume has been uploaded successfully and is now visible to companies."
        )

        messages.success(
            request,
            "Resume uploaded successfully!"
        )

        return redirect("upload_resume")

    return render(
        request,
        "upload_resume.html",
        {
            "candidate": candidate
        }
    )


def interview_status(request):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:

        messages.error(
            request,
            "Please login as candidate first."
        )

        return redirect("candidate_login")

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    interviews = (
        Interview.objects
        .filter(
            application__candidate=candidate
        )
        .select_related(
            "application",
            "application__job",
            "application__job__company"
        )
        .order_by("-interview_date")
    )

    upcoming = interviews.filter(
        status="Scheduled"
    ).first()

    return render(
        request,
        "Interview_status.html",
        {
            "candidate": candidate,
            "interviews": interviews,
            "upcoming": upcoming,
        }
    )


# ---------------- NOTIFICATIONS ----------------

def notification(request):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:

        messages.error(
            request,
            "Please login as candidate first."
        )

        return redirect("candidate_login")

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    notifications = (
        Notification.objects
        .filter(candidate=candidate)
        .order_by("-created_at")
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        "notification.html",
        {
            "candidate": candidate,
            "notifications": notifications,
            "unread_count": unread_count,
        }
    )


def mark_notification_read(
    request,
    notification_id
):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:
        return redirect("candidate_login")

    Notification.objects.filter(
        id=notification_id,
        candidate_id=candidate_id
    ).update(
        is_read=True
    )

    return redirect("notification")


def delete_notification(
    request,
    notification_id
):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:
        return redirect("candidate_login")

    Notification.objects.filter(
        id=notification_id,
        candidate_id=candidate_id
    ).delete()

    return redirect("notification")


# ---------------- COMPANY ----------------

def company_register(request):

    if request.method == "POST":

        company_name = request.POST.get(
            "company_name"
        )

        hr_name = request.POST.get(
            "hr_name"
        )

        email = request.POST.get(
            "email"
        )

        mobile = request.POST.get(
            "mobile"
        )

        address = request.POST.get(
            "address"
        )

        password = request.POST.get(
            "password"
        )

        if Company.objects.filter(
            email=email
        ).exists():

            messages.error(
                request,
                "Email already registered. Please login."
            )

            return redirect(
                "company_register"
            )

        Company.objects.create(
            company_name=company_name,
            hr_name=hr_name,
            email=email,
            mobile=mobile,
            address=address,
            password=password,
        )

        messages.success(
            request,
            "Registration successful! Please login."
        )

        return redirect(
            "company_login"
        )

    return render(
        request,
        "company_ragister.html"
    )


def company_login(request):

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        try:

            company = Company.objects.get(
                email=email,
                password=password
            )

            request.session["company_id"] = company.id
            request.session["company_name"] = (
                company.company_name
            )

            messages.success(
                request,
                "Login successful!"
            )

            return redirect(
                "company_dashboard"
            )

        except Company.DoesNotExist:

            messages.error(
                request,
                "Invalid email or password"
            )

            return redirect(
                "company_login"
            )

    return render(
        request,
        "company_login.html"
    )


def post_job(request):

    company_id = request.session.get(
        "company_id"
    )

    if not company_id:

        messages.error(
            request,
            "Please login as company first."
        )

        return redirect(
            "company_login"
        )

    if request.method == "POST":

        title = request.POST.get("title")
        description = request.POST.get("description")
        location = request.POST.get("location")
        salary = request.POST.get("salary")
        job_type = request.POST.get("job_type")

        company = Company.objects.get(
            id=company_id
        )

        # Save the job
        job = Job.objects.create(
            company=company,
            title=title,
            description=description,
            location=location,
            salary=salary,
            job_type=job_type,
        )

        # Notify all existing candidates
        for candidate in Candidate.objects.all():

            create_notification(
                candidate,
                "job",
                "💼 New Job Posted",
                "A new "
                + job.title
                + " job has been posted by "
                + company.company_name
                + "."
            )

        messages.success(
            request,
            "Job posted successfully!"
        )

        return redirect(
            "company_dashboard"
        )

    return render(
        request,
        "post_job.html"
    )


def company_dashboard(request):

    company_id = request.session.get(
        "company_id"
    )

    if not company_id:
        return redirect("company_login")

    company = Company.objects.get(
        id=company_id
    )

    jobs = (
        Job.objects
        .filter(company=company)
        .order_by("-posted_at")
    )

    applications = (
        Application.objects
        .filter(job__company=company)
        .order_by("-applied_at")
    )

    interviews_count = (
        Interview.objects
        .filter(
            application__job__company=company
        )
        .count()
    )

    context = {
        "jobs": jobs,
        "company": company,
        "applications": applications,
        "total_candidates": applications.count(),
        "shortlisted_count": applications.filter(
            status="Shortlisted"
        ).count(),
        "interviews_count": interviews_count,
    }

    return render(
        request,
        "company_dashboard.html",
        context
    )


def update_application_status(
    request,
    application_id,
    new_status
):

    company_id = request.session.get(
        "company_id"
    )

    if not company_id:
        return redirect("company_login")

    application = Application.objects.get(
        id=application_id
    )

    old_status = application.status

    application.status = new_status
    application.save()

    # Only create notification when status actually changes
    if old_status != new_status:

        if new_status == "Shortlisted":

            create_notification(
                application.candidate,
                "shortlisted",
                "✅ Application Shortlisted",
                "Congratulations! Your application for "
                + application.job.title
                + " at "
                + application.job.company.company_name
                + " has been shortlisted."
            )

        elif new_status == "Rejected":

            create_notification(
                application.candidate,
                "rejected",
                "❌ Application Update",
                "Your application for "
                + application.job.title
                + " at "
                + application.job.company.company_name
                + " was not selected."
            )

    messages.success(
        request,
        "Candidate marked as " + new_status
    )

    return redirect(
        "company_dashboard"
    )


def schedule_interview(
    request,
    application_id
):

    company_id = request.session.get(
        "company_id"
    )

    if not company_id:
        return redirect("company_login")

    application = Application.objects.get(
        id=application_id
    )

    if request.method == "POST":

        interview_date = request.POST.get(
            "interview_date"
        )

        interview_time = request.POST.get(
            "interview_time"
        )

        mode = request.POST.get(
            "mode"
        )

        meeting_link = request.POST.get(
            "meeting_link"
        )

        interview, created = (
            Interview.objects.get_or_create(
                application=application
            )
        )

        # Remember whether this was already scheduled
        was_scheduled = (
            interview.status == "Scheduled"
        )

        interview.interview_date = interview_date
        interview.interview_time = interview_time
        interview.mode = mode
        interview.meeting_link = meeting_link
        interview.status = "Scheduled"

        interview.save()

        application.status = (
            "Interview Scheduled"
        )

        application.save()

        # Notify only for a newly scheduled interview
        if not was_scheduled:

            create_notification(
                application.candidate,
                "interview",
                "🎉 Interview Scheduled",
                "Your interview with "
                + application.job.company.company_name
                + " for "
                + application.job.title
                + " has been scheduled."
            )

        messages.success(
            request,
            "Interview scheduled successfully!"
        )

        return redirect(
            "company_dashboard"
        )

    existing = (
        Interview.objects
        .filter(application=application)
        .first()
    )

    return render(
        request,
        "schedule_interview.html",
        {
            "application": application,
            "interview": existing,
        }
    )

# ---------------- COMPANY INTERVIEWS ----------------

def company_interviews(request):

    company_id = request.session.get("company_id")

    if not company_id:
        return redirect("company_login")

    interviews = Interview.objects.filter(
        application__job__company_id=company_id
    ).select_related(
        "application__candidate",
        "application__job"
    ).order_by(
        "-interview_date",
        "-interview_time"
    )

    return render(
        request,
        "company_interviews.html",
        {
            "interviews": interviews
        }
    )
# ---------------- JOBS ----------------

def job_list(request):

    jobs = (
        Job.objects
        .all()
        .order_by("-posted_at")
    )

    candidate_id = request.session.get(
        "candidate_id"
    )

    job_data = []

    if candidate_id:

        candidate = Candidate.objects.get(
            id=candidate_id
        )

        for job in jobs:

            job_text = (
                job.title
                + " "
                + job.description
            )

            match = calculate_match(
                candidate.skills,
                job_text
            )

            job_data.append({
                "job": job,
                "match": match
            })

    else:

        for job in jobs:

            job_data.append({
                "job": job,
                "match": None
            })

    return render(
        request,
        "job_list.html",
        {
            "job_data": job_data
        }
    )


def apply_job(request, job_id):

    candidate_id = request.session.get(
        "candidate_id"
    )

    if not candidate_id:

        messages.error(
            request,
            "Please login as candidate first."
        )

        return redirect(
            "candidate_login"
        )

    job = Job.objects.get(
        id=job_id
    )

    candidate = Candidate.objects.get(
        id=candidate_id
    )

    if Application.objects.filter(
        job=job,
        candidate=candidate
    ).exists():

        messages.error(
            request,
            "You already applied for this job."
        )

    else:

        Application.objects.create(
            job=job,
            candidate=candidate
        )

        # Create application notification
        create_notification(
            candidate,
            "application",
            "📋 Application Submitted",
            "Your application for "
            + job.title
            + " at "
            + job.company.company_name
            + " has been submitted successfully."
        )

        messages.success(
            request,
            "Applied successfully!"
        )

    return redirect(
        "job_list"
    )


# ---------------- ADMIN ----------------

def admin_login(request):

    if request.method == "POST":

        username = request.POST.get(
            "username"
        )

        password = request.POST.get(
            "password"
        )

        if (
            username == ADMIN_USERNAME
            and password == ADMIN_PASSWORD
        ):

            request.session["is_admin"] = True

            messages.success(
                request,
                "Login successful!"
            )

            return redirect(
                "admin_dashboard"
            )

        else:

            messages.error(
                request,
                "Invalid admin credentials"
            )

            return redirect(
                "admin_login"
            )

    return render(
        request,
        "admin_login.html"
    )


def admin_dashboard(request):

    if not request.session.get(
        "is_admin"
    ):

        return redirect("admin_login")

    candidates = (
        Candidate.objects
        .all()
        .order_by("-created_at")
    )

    companies = (
        Company.objects
        .all()
        .order_by("-created_at")
    )

    jobs = (
        Job.objects
        .all()
        .order_by("-posted_at")
    )

    applications = (
        Application.objects
        .all()
        .order_by("-applied_at")
    )

    context = {
        "candidates": candidates,
        "companies": companies,
        "jobs": jobs,
        "applications": applications,
        "candidates_count": candidates.count(),
        "companies_count": companies.count(),
        "jobs_count": jobs.count(),
        "applications_count": applications.count(),
    }

    return render(
        request,
        "admin_dashboard.html",
        context
    )


def admin_delete_candidate(
    request,
    candidate_id
):

    if not request.session.get(
        "is_admin"
    ):

        return redirect("admin_login")

    Candidate.objects.filter(
        id=candidate_id
    ).delete()

    messages.success(
        request,
        "Candidate deleted."
    )

    return redirect(
        "admin_dashboard"
    )


def admin_delete_company(
    request,
    company_id
):

    if not request.session.get(
        "is_admin"
    ):

        return redirect("admin_login")

    Company.objects.filter(
        id=company_id
    ).delete()

    messages.success(
        request,
        "Company deleted."
    )

    return redirect(
        "admin_dashboard"
    )

def company_applications(request):
    if "company_id" not in request.session:
        messages.error(request, "Please login as a company first.")
        return redirect("company_login")

    company_id = request.session.get("company_id")

    try:
        company = Company.objects.get(id=company_id)
    except Company.DoesNotExist:
        request.session.flush()
        messages.error(request, "Company account not found. Please login again.")
        return redirect("company_login")

    applications = (
        Application.objects
        .filter(job__company=company)
        .select_related("candidate", "job")
        .order_by("-applied_at")
    )

    return render(
        request,
        "company_applications.html",
        {
            "company": company,
            "applications": applications,
        }
    )

def company_candidates(request):
    if "company_id" not in request.session:
        messages.error(request, "Please login as a company first.")
        return redirect("company_login")

    company_id = request.session.get("company_id")

    try:
        company = Company.objects.get(id=company_id)
    except Company.DoesNotExist:
        request.session.flush()
        messages.error(request, "Company account not found. Please login again.")
        return redirect("company_login")

    applications = (
        Application.objects
        .filter(job__company=company)
        .select_related("candidate", "job")
        .order_by("-applied_at")
    )

    candidates = {}

    for application in applications:
        candidate = application.candidate

        if candidate.id not in candidates:
            candidates[candidate.id] = {
                "candidate": candidate,
                "applications": 0,
                "latest_job": application.job.title,
                "latest_status": application.status,
                "latest_applied": application.applied_at,
            }

        candidates[candidate.id]["applications"] += 1

    candidate_list = list(candidates.values())

    return render(
        request,
        "company_candidates.html",
        {
            "company": company,
            "candidates": candidate_list,
        }
    )