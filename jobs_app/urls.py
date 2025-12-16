from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    JobViewSet, EmployerJobViewSet, ApplicationViewSet, 
    CompanyViewSet, ProfileViewSet, admin_stats, 
    approve_job, admin_pending_jobs
)

router = DefaultRouter()
router.register(r'jobs', JobViewSet, basename='job')
router.register(r'employer/jobs', EmployerJobViewSet, basename='employer-job')
router.register(r'applications', ApplicationViewSet, basename='application')
router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'profile', ProfileViewSet, basename='profile')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/stats/', admin_stats, name='admin-stats'),
    path('admin/jobs/<int:job_id>/approve/', approve_job, name='approve-job'),
    path('admin/jobs/pending/', admin_pending_jobs, name='pending-jobs'),
]