from rest_framework import serializers
from .models import User, Company, Job, Application, Profile

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'profile_picture']
        read_only_fields = ['id']

class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Profile
        fields = '__all__'

class CompanySerializer(serializers.ModelSerializer):
    employer_name = serializers.CharField(source='employer.username', read_only=True)
    
    class Meta:
        model = Company
        fields = '__all__'
        read_only_fields = ['employer', 'created_at']

class JobListSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    company_logo = serializers.URLField(source='company.logo', read_only=True)
    applications_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company_name', 'company_logo', 'location', 
            'job_type', 'experience_required', 'salary_min', 'salary_max',
            'category', 'is_featured', 'status', 'created_at', 'applications_count'
        ]

class JobDetailSerializer(serializers.ModelSerializer):
    company = CompanySerializer(read_only=True)
    employer_name = serializers.CharField(source='employer.username', read_only=True)
    applications_count = serializers.IntegerField(read_only=True)
    skills_list = serializers.SerializerMethodField()
    
    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ['employer', 'status', 'created_at', 'updated_at']
    
    def get_skills_list(self, obj):
        if obj.skills:
            return [skill.strip() for skill in obj.skills.split(',')]
        return []

class JobCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        exclude = ['employer', 'status']

class ApplicationSerializer(serializers.ModelSerializer):
    applicant = UserSerializer(read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    company_name = serializers.CharField(source='job.company.name', read_only=True)
    
    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ['applicant', 'applied_at', 'updated_at']

class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ['job', 'cover_letter', 'resume_url']

class DashboardStatsSerializer(serializers.Serializer):
    total_users = serializers.IntegerField()
    total_employers = serializers.IntegerField()
    total_jobs = serializers.IntegerField()
    pending_jobs = serializers.IntegerField()
    approved_jobs = serializers.IntegerField()
    total_applications = serializers.IntegerField()