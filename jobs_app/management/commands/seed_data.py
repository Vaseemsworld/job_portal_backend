# Create this file: jobs/management/commands/seed_data.py

from django.core.management.base import BaseCommand
from jobs_app.models import User, Company, Job, Profile
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Seed the database with dummy data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')
        
        # Create Admin
        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@jobportal.com',
                'role': 'admin',
                'first_name': 'Admin',
                'last_name': 'User'
            }
        )
        admin.set_password('admin123')
        admin.save()
        
        # Create Employers
        employers_data = [
            {'username': 'techcorp', 'email': 'hr@techcorp.com', 'first_name': 'Tech', 'last_name': 'Corp'},
            {'username': 'innovate', 'email': 'jobs@innovate.com', 'first_name': 'Innovate', 'last_name': 'Solutions'},
            {'username': 'startupxyz', 'email': 'careers@startupxyz.com', 'first_name': 'Startup', 'last_name': 'XYZ'},
        ]
        
        employers = []
        for emp_data in employers_data:
            emp, _ = User.objects.get_or_create(
                username=emp_data['username'],
                defaults={**emp_data, 'role': 'employer'}
            )
            emp.set_password('employer123')
            emp.save()
            employers.append(emp)
        
        # Create Job Seekers
        seekers_data = [
            {'username': 'john_dev', 'email': 'john@email.com', 'first_name': 'John', 'last_name': 'Doe'},
            {'username': 'jane_designer', 'email': 'jane@email.com', 'first_name': 'Jane', 'last_name': 'Smith'},
        ]
        
        for seeker_data in seekers_data:
            seeker, created = User.objects.get_or_create(
                username=seeker_data['username'],
                defaults={**seeker_data, 'role': 'job_seeker'}
            )
            seeker.set_password('seeker123')
            seeker.save()
            
            if created:
                Profile.objects.create(
                    user=seeker,
                    bio=f'Passionate professional seeking opportunities',
                    skills='Python, JavaScript, React, Django',
                    experience_years=3
                )
        
        # Create Companies
        companies_data = [
            {
                'employer': employers[0],
                'name': 'TechCorp International',
                'description': 'Leading technology company specializing in cloud solutions',
                'logo': 'https://via.placeholder.com/150',
                'website': 'https://techcorp.example.com',
                'location': 'San Francisco, CA',
                'industry': 'Technology',
                'company_size': '500-1000'
            },
            {
                'employer': employers[1],
                'name': 'Innovate Solutions',
                'description': 'Digital transformation and consulting services',
                'logo': 'https://via.placeholder.com/150',
                'website': 'https://innovate.example.com',
                'location': 'New York, NY',
                'industry': 'Consulting',
                'company_size': '100-500'
            },
            {
                'employer': employers[2],
                'name': 'StartupXYZ',
                'description': 'Fast-growing fintech startup',
                'logo': 'https://via.placeholder.com/150',
                'website': 'https://startupxyz.example.com',
                'location': 'Austin, TX',
                'industry': 'Fintech',
                'company_size': '10-50'
            },
        ]
        
        companies = []
        for comp_data in companies_data:
            comp, _ = Company.objects.get_or_create(
                name=comp_data['name'],
                defaults=comp_data
            )
            companies.append(comp)
        
        # Create Jobs
        jobs_data = [
            {
                'company': companies[0],
                'employer': employers[0],
                'title': 'Senior Full Stack Developer',
                'description': 'We are seeking an experienced Full Stack Developer to join our team.',
                'requirements': 'Bachelor degree in CS, 5+ years experience, Strong knowledge of React and Node.js',
                'responsibilities': 'Design and develop web applications, Collaborate with cross-functional teams, Code reviews',
                'location': 'San Francisco, CA',
                'job_type': 'full_time',
                'experience_required': '5-10',
                'salary_min': 120000,
                'salary_max': 160000,
                'skills': 'React, Node.js, PostgreSQL, AWS, Docker',
                'category': 'Software Development',
                'vacancies': 2,
                'status': 'approved',
                'is_featured': True,
                'deadline': date.today() + timedelta(days=30)
            },
            {
                'company': companies[0],
                'employer': employers[0],
                'title': 'Frontend Developer',
                'description': 'Join our frontend team to build amazing user experiences.',
                'requirements': '3+ years React experience, Strong CSS skills',
                'responsibilities': 'Build responsive UIs, Optimize performance, Work with designers',
                'location': 'San Francisco, CA',
                'job_type': 'full_time',
                'experience_required': '3-5',
                'salary_min': 90000,
                'salary_max': 120000,
                'skills': 'React, TypeScript, CSS, Tailwind',
                'category': 'Software Development',
                'vacancies': 1,
                'status': 'approved',
                'is_featured': False,
                'deadline': date.today() + timedelta(days=25)
            },
            {
                'company': companies[1],
                'employer': employers[1],
                'title': 'UI/UX Designer',
                'description': 'Creative designer needed for enterprise products.',
                'requirements': '4+ years design experience, Portfolio required',
                'responsibilities': 'Create wireframes and prototypes, Conduct user research',
                'location': 'New York, NY',
                'job_type': 'full_time',
                'experience_required': '3-5',
                'salary_min': 80000,
                'salary_max': 110000,
                'skills': 'Figma, Adobe XD, User Research, Prototyping',
                'category': 'Design',
                'vacancies': 1,
                'status': 'approved',
                'is_featured': True,
                'deadline': date.today() + timedelta(days=20)
            },
            {
                'company': companies[1],
                'employer': employers[1],
                'title': 'Data Analyst',
                'description': 'Analyze business data and provide insights.',
                'requirements': 'SQL expertise, Python knowledge, Statistics background',
                'responsibilities': 'Create reports, Build dashboards, Data visualization',
                'location': 'Remote',
                'job_type': 'remote',
                'experience_required': '1-3',
                'salary_min': 70000,
                'salary_max': 95000,
                'skills': 'SQL, Python, Tableau, Excel',
                'category': 'Data Science',
                'vacancies': 1,
                'status': 'approved',
                'is_featured': False,
                'deadline': date.today() + timedelta(days=35)
            },
            {
                'company': companies[2],
                'employer': employers[2],
                'title': 'Backend Engineer',
                'description': 'Build scalable backend systems for our fintech platform.',
                'requirements': '3+ years backend experience, Strong Python skills',
                'responsibilities': 'Design APIs, Database optimization, Security implementation',
                'location': 'Austin, TX',
                'job_type': 'full_time',
                'experience_required': '3-5',
                'salary_min': 100000,
                'salary_max': 130000,
                'skills': 'Python, Django, PostgreSQL, Redis, AWS',
                'category': 'Software Development',
                'vacancies': 2,
                'status': 'approved',
                'is_featured': True,
                'deadline': date.today() + timedelta(days=28)
            },
            {
                'company': companies[2],
                'employer': employers[2],
                'title': 'Marketing Intern',
                'description': 'Learn digital marketing in a fast-paced startup.',
                'requirements': 'Currently enrolled in college, Social media savvy',
                'responsibilities': 'Content creation, Social media management, Analytics',
                'location': 'Austin, TX',
                'job_type': 'internship',
                'experience_required': '0-1',
                'salary_min': 15,
                'salary_max': 20,
                'skills': 'Social Media, Content Writing, Analytics',
                'category': 'Marketing',
                'vacancies': 1,
                'status': 'pending',
                'is_featured': False,
                'deadline': date.today() + timedelta(days=15)
            },
        ]
        
        for job_data in jobs_data:
            Job.objects.get_or_create(
                title=job_data['title'],
                company=job_data['company'],
                defaults=job_data
            )
        
        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
        self.stdout.write(f'Admin: admin / admin123')
        self.stdout.write(f'Employer: techcorp / employer123')
        self.stdout.write(f'Job Seeker: john_dev / seeker123')