from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q, Count
from .models import User, Company, Job, Application, Profile
from .serializers import (
    UserSerializer, CompanySerializer, JobListSerializer, 
    JobDetailSerializer, JobCreateSerializer, ApplicationSerializer,
    ApplicationCreateSerializer, ProfileSerializer, DashboardStatsSerializer
)

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.select_related('company', 'employer').annotate(
        applications_count=Count('applications')
    )
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'location', 'skills', 'category']
    ordering_fields = ['created_at', 'salary_min', 'applications_count']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return JobListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return JobCreateSerializer
        return JobDetailSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        queryset = self.queryset
        
        # Filter by status for public listings
        if self.action in ['list', 'retrieve']:
            queryset = queryset.filter(status='approved')
        
        # Filters
        job_type = self.request.query_params.get('job_type', None)
        experience = self.request.query_params.get('experience', None)
        location = self.request.query_params.get('location', None)
        category = self.request.query_params.get('category', None)
        is_featured = self.request.query_params.get('is_featured', None)
        
        if job_type:
            queryset = queryset.filter(job_type=job_type)
        if experience:
            queryset = queryset.filter(experience_required=experience)
        if location:
            queryset = queryset.filter(location__icontains=location)
        if category:
            queryset = queryset.filter(category__icontains=category)
        if is_featured:
            queryset = queryset.filter(is_featured=True)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(employer=self.request.user)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        categories = Job.objects.filter(status='approved').values_list('category', flat=True).distinct()
        return Response(list(categories))
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        featured_jobs = self.get_queryset().filter(is_featured=True)[:6]
        serializer = JobListSerializer(featured_jobs, many=True)
        return Response(serializer.data)


class EmployerJobViewSet(viewsets.ModelViewSet):
    serializer_class = JobDetailSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Job.objects.filter(employer=self.request.user).annotate(
            applications_count=Count('applications')
        )
    
    def perform_create(self, serializer):
        serializer.save(employer=self.request.user)


class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'job_seeker':
            return Application.objects.filter(applicant=user).select_related('job', 'job__company')
        elif user.role == 'employer':
            return Application.objects.filter(job__employer=user).select_related('applicant', 'job')
        return Application.objects.none()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        return ApplicationSerializer
    
    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)
    
    def create(self, request, *args, **kwargs):
        # Check if already applied
        job_id = request.data.get('job')
        if Application.objects.filter(job_id=job_id, applicant=request.user).exists():
            return Response(
                {'detail': 'You have already applied for this job.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().create(request, *args, **kwargs)


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'employer':
            return Company.objects.filter(employer=self.request.user)
        return Company.objects.all()
    
    def perform_create(self, serializer):
        serializer.save(employer=self.request.user)


class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        profile, created = Profile.objects.get_or_create(user=request.user)
        
        if request.method == 'GET':
            serializer = ProfileSerializer(profile)
            return Response(serializer.data)
        
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_stats(request):
    if request.user.role != 'admin':
        return Response({'detail': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)
    
    stats = {
        'total_users': User.objects.count(),
        'total_employers': User.objects.filter(role='employer').count(),
        'total_jobs': Job.objects.count(),
        'pending_jobs': Job.objects.filter(status='pending').count(),
        'approved_jobs': Job.objects.filter(status='approved').count(),
        'total_applications': Application.objects.count(),
    }
    
    serializer = DashboardStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_job(request, job_id):
    if request.user.role != 'admin':
        return Response({'detail': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        job = Job.objects.get(id=job_id)
        action = request.data.get('action')  # 'approve' or 'reject'
        
        if action == 'approve':
            job.status = 'approved'
        elif action == 'reject':
            job.status = 'rejected'
        else:
            return Response({'detail': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
        
        job.save()
        serializer = JobDetailSerializer(job)
        return Response(serializer.data)
    
    except Job.DoesNotExist:
        return Response({'detail': 'Job not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_pending_jobs(request):
    if request.user.role != 'admin':
        return Response({'detail': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)
    
    pending_jobs = Job.objects.filter(status='pending').select_related('company', 'employer')
    serializer = JobDetailSerializer(pending_jobs, many=True)
    return Response(serializer.data)