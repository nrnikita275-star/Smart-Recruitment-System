from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views


urlpatterns = [

    # ================= MAIN =================

    path(
        "",
        views.page,
        {"template_name": "index1.html"},
        name="home"
    ),

    path(
        "logout/",
        views.logout_user,
        name="logout"
    ),


    # ================= CANDIDATE =================

    path(
        "candidate/login/",
        views.candidate_login,
        name="candidate_login"
    ),

    path(
        "candidate/register/",
        views.candidate_register,
        name="candidate_register"
    ),

    path(
        "candidate/dashboard/",
        views.candidate_dashboard,
        name="candidate_dashboard"
    ),

    path(
        "candidate/profile/",
        views.candidate_profile,
        name="candidate_profile"
    ),

    path(
        "candidate/applied-jobs/",
        views.applied_jobs,
        name="applied_jobs"
    ),

    path(
        "candidate/upload-resume/",
        views.upload_resume,
        name="upload_resume"
    ),

    path(
        "interview-status/",
        views.interview_status,
        name="interview_status"
    ),

    path(
        "notification/",
        views.notification,
        name="notification"
    ),

    path(
        "notification/<int:notification_id>/read/",
        views.mark_notification_read,
        name="mark_notification_read"
    ),

    path(
        "notification/<int:notification_id>/delete/",
        views.delete_notification,
        name="delete_notification"
    ),


    # ================= COMPANY =================

    path(
        "company/login/",
        views.company_login,
        name="company_login"
    ),

    path(
        "company/register/",
        views.company_register,
        name="company_register"
    ),

    path(
        "company/dashboard/",
        views.company_dashboard,
        name="company_dashboard"
    ),

    path(
        "company/post-job/",
        views.post_job,
        name="post_job"
    ),

    path(
        "company/applications/",
        views.company_applications,
        name="company_applications"
    ),

    path(
    "company/interviews/",
    views.company_interviews,
    name="company_interviews"
),


    # ================= APPLICATION MANAGEMENT =================

    path(
        "application/<int:application_id>/shortlist/",
        views.update_application_status,
        {"new_status": "Shortlisted"},
        name="shortlist_application"
    ),

    path(
        "application/<int:application_id>/reject/",
        views.update_application_status,
        {"new_status": "Rejected"},
        name="reject_application"
    ),

    path(
        "application/<int:application_id>/schedule/",
        views.schedule_interview,
        name="schedule_interview"
    ),


    # ================= JOBS =================

    path(
        "jobs/",
        views.job_list,
        name="job_list"
    ),

    path(
        "jobs/apply/<int:job_id>/",
        views.apply_job,
        name="apply_job"
    ),


    # ================= ADMIN =================

    path(
        "admin/",
        admin.site.urls
    ),

    path(
        "admin-login/",
        views.admin_login,
        name="admin_login"
    ),

    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),

    path(
        "admin/delete-candidate/<int:candidate_id>/",
        views.admin_delete_candidate,
        name="admin_delete_candidate"
    ),

    path(
        "admin/delete-company/<int:company_id>/",
        views.admin_delete_company,
        name="admin_delete_company"
    ),

    path(
    "company/candidates/",
    views.company_candidates,
    name="company_candidates"
),
]


# ================= MEDIA FILES =================

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

