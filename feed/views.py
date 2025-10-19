from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse
from .models import (
    Post, PostImage, PostVideo, PostLike, Comment,
    Job, JobApplication, SavedJob, SavedPost,
    UserProfile, Skill, Experience, Badge,
    Company, Connection, Notification,
    LearningCategory, LearningModule, UserProgress, CompetenceAchievement
)


def home(request):
    """Feed home page with posts"""
    # Get all posts ordered by creation date
    posts = Post.objects.filter(is_public=True).select_related(
        'author', 'author__profile'
    ).prefetch_related('images', 'videos', 'comments__author__profile').order_by('-created_at')
    
    # Add user_has_liked attribute to each post
    if request.user.is_authenticated:
        user_likes = PostLike.objects.filter(
            user=request.user,
            post__in=posts
        ).values_list('post_id', flat=True)
        
        for post in posts:
            post.user_has_liked = post.id in user_likes
            # Get top 3 comments for each post
            post.top_comments = post.comments.all().select_related('author', 'author__profile').order_by('-created_at')[:3]
    
    # Get recommended profiles
    recommended_profiles = UserProfile.objects.exclude(
        user=request.user if request.user.is_authenticated else None
    ).select_related('user').order_by('-profile_views')[:5]
    
    # Get featured jobs
    featured_jobs = Job.objects.filter(
        is_active=True,
        is_featured=True
    ).select_related('posted_by').order_by('-created_at')[:3]
    
    context = {
        'posts': posts[:20],  # Limit to 20 posts
        'recommended_profiles': recommended_profiles,
        'featured_jobs': featured_jobs,
    }
    
    return render(request, 'feed/home.html', context)


def profile(request, username):
    """User profile page"""
    profile_user = get_object_or_404(User, username=username)
    
    # Increment profile views
    if request.user.is_authenticated and request.user != profile_user:
        profile_user.profile.profile_views += 1
        profile_user.profile.save()
    
    # Get user's posts
    user_posts = Post.objects.filter(
        author=profile_user
    ).prefetch_related('images', 'videos').order_by('-created_at')
    
    # Add user_has_liked attribute
    if request.user.is_authenticated:
        user_likes = PostLike.objects.filter(
            user=request.user,
            post__in=user_posts
        ).values_list('post_id', flat=True)
        
        for post in user_posts:
            post.user_has_liked = post.id in user_likes
    
    # Get similar profiles
    similar_profiles = UserProfile.objects.exclude(
        user=profile_user
    ).select_related('user').order_by('?')[:5]
    
    context = {
        'profile_user': profile_user,
        'user_posts': user_posts,
        'similar_profiles': similar_profiles,
    }
    
    return render(request, 'feed/profile.html', context)


def jobs(request):
    """Jobs listing page"""
    # Get search query and filter type
    query = request.GET.get('q', '')
    filter_type = request.GET.get('filter', 'all')  # all, applied, saved
    
    # Base queryset
    if filter_type == 'applied' and request.user.is_authenticated:
        # Get jobs that the user has applied for
        applied_job_ids = JobApplication.objects.filter(
            applicant=request.user
        ).values_list('job_id', flat=True)
        jobs_list = Job.objects.filter(
            id__in=applied_job_ids,
            is_active=True
        ).select_related('posted_by', 'company').prefetch_related('required_skills')
    elif filter_type == 'saved' and request.user.is_authenticated:
        # Get jobs that the user has saved
        saved_job_ids = SavedJob.objects.filter(
            user=request.user
        ).values_list('job_id', flat=True)
        jobs_list = Job.objects.filter(
            id__in=saved_job_ids,
            is_active=True
        ).select_related('posted_by', 'company').prefetch_related('required_skills')
    else:
        # Get all active jobs
        jobs_list = Job.objects.filter(is_active=True).select_related(
            'posted_by', 'company'
        ).prefetch_related('required_skills')
    
    # Apply search filter
    if query:
        jobs_list = jobs_list.filter(
            Q(title__icontains=query) |
            Q(company_name__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )
    
    jobs_list = jobs_list.order_by('-created_at')
    
    # Add saved status to each job if user is authenticated (after all filtering)
    if request.user.is_authenticated:
        saved_job_ids = SavedJob.objects.filter(
            user=request.user,
            job__in=jobs_list
        ).values_list('job_id', flat=True)
        
        for job in jobs_list:
            job.user_has_saved = job.id in saved_job_ids
    
    # Pagination
    paginator = Paginator(jobs_list, 10)
    page_number = request.GET.get('page')
    jobs_page = paginator.get_page(page_number)
    
    # Get featured companies
    featured_companies = Company.objects.annotate(
        open_positions=Count('jobs', filter=Q(jobs__is_active=True))
    ).order_by('-open_positions')[:5]
    
    context = {
        'jobs': jobs_page,
        'featured_companies': featured_companies,
        'current_filter': filter_type,
    }
    
    return render(request, 'feed/jobs.html', context)


def job_detail(request, job_id):
    """Job detail page"""
    job = get_object_or_404(
        Job.objects.select_related('posted_by', 'company').prefetch_related('required_skills'),
        id=job_id
    )
    
    # Increment views
    job.views_count += 1
    job.save()
    
    # Check if user has applied and saved
    user_has_applied = False
    user_has_saved = False
    if request.user.is_authenticated:
        user_has_applied = JobApplication.objects.filter(
            job=job,
            applicant=request.user
        ).exists()
        user_has_saved = SavedJob.objects.filter(
            job=job,
            user=request.user
        ).exists()
    
    # Add user_has_saved attribute to job object
    job.user_has_saved = user_has_saved
    
    # Get similar jobs
    similar_jobs = Job.objects.filter(
        is_active=True,
        job_type=job.job_type
    ).exclude(id=job.id).order_by('?')[:5]
    
    context = {
        'job': job,
        'user_has_applied': user_has_applied,
        'user_has_saved': user_has_saved,
        'similar_jobs': similar_jobs,
    }
    
    return render(request, 'feed/job_detail.html', context)


@login_required
def create_post(request):
    """Create a new post"""
    if request.method == 'POST':
        content = request.POST.get('content')
        
        if content:
            # Create post
            post = Post.objects.create(
                author=request.user,
                content=content
            )
            
            # Handle multiple images
            images = request.FILES.getlist('images')
            for image in images:
                PostImage.objects.create(
                    post=post,
                    image=image
                )
            
            # Handle video
            video = request.FILES.get('video')
            if video:
                PostVideo.objects.create(
                    post=post,
                    video=video
                )
            
            messages.success(request, 'Post created successfully!')
        else:
            messages.error(request, 'Post content cannot be empty.')
    
    return redirect('feed:home')


@login_required
def create_job(request):
    """Create a new job posting"""
    if not request.user.profile.is_business_admin:
        messages.error(request, 'You must be a business admin to post jobs.')
        return redirect('feed:jobs')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        company_name = request.POST.get('company_name')
        location = request.POST.get('location')
        job_type = request.POST.get('job_type')
        experience_level = request.POST.get('experience_level')
        salary_range = request.POST.get('salary_range', '')
        description = request.POST.get('description')
        skills_str = request.POST.get('skills', '')
        company_logo = request.FILES.get('company_logo')
        
        if title and company_name and location and job_type and experience_level and description:
            # Create job
            job = Job.objects.create(
                title=title,
                company_name=company_name,
                location=location,
                job_type=job_type,
                experience_level=experience_level,
                salary_range=salary_range,
                description=description,
                posted_by=request.user,
                company_logo=company_logo
            )
            
            # Add skills
            if skills_str:
                skill_names = [s.strip() for s in skills_str.split(',')]
                for skill_name in skill_names:
                    if skill_name:
                        skill, created = Skill.objects.get_or_create(name=skill_name)
                        job.required_skills.add(skill)
            
            messages.success(request, 'Job posted successfully!')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    return redirect('feed:jobs')


@login_required
def apply_job(request, job_id):
    """Apply for a job"""
    job = get_object_or_404(Job, id=job_id)
    
    if request.method == 'POST':
        # Check if already applied
        if JobApplication.objects.filter(job=job, applicant=request.user).exists():
            messages.warning(request, 'You have already applied for this job.')
        else:
            # Create application
            JobApplication.objects.create(
                job=job,
                applicant=request.user
            )
            
            # Increment applicants count
            job.applicants_count += 1
            job.save()
            
            messages.success(request, 'Application submitted successfully!')
    
    return redirect('feed:job_detail', job_id=job_id)


@login_required
def withdraw_application(request, job_id):
    """Withdraw job application (API endpoint)"""
    if request.method == 'POST':
        job = get_object_or_404(Job, id=job_id)
        
        # Check if user has applied for this job
        application = JobApplication.objects.filter(
            applicant=request.user,
            job=job
        ).first()
        
        if not application:
            return JsonResponse({
                'success': False,
                'error': 'You have not applied for this job.'
            })
        
        # Delete the application
        application.delete()
        
        # Update job applicants count
        job.applicants_count = job.applications.count()
        job.save()
        
        # Return JSON response for AJAX requests
        if request.content_type == 'application/json' or request.GET.get('ajax'):
            return JsonResponse({
                'success': True,
                'message': 'Application withdrawn successfully!',
                'applicants_count': job.applicants_count
            })
        else:
            # For form submissions, redirect with message
            messages.success(request, 'Application withdrawn successfully!')
            return redirect('feed:job_detail', job_id=job_id)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def like_post(request, post_id):
    """Like or unlike a post (API endpoint)"""
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        
        # Check if already liked
        like, created = PostLike.objects.get_or_create(
            user=request.user,
            post=post
        )
        
        if not created:
            # Unlike
            like.delete()
            post.likes_count = max(0, post.likes_count - 1)
            post.save()
            liked = False
        else:
            # Like
            post.likes_count += 1
            post.save()
            liked = True
        
        return JsonResponse({
            'liked': liked,
            'likes_count': post.likes_count
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def comment_post(request, post_id):
    """Add a comment to a post (API endpoint)"""
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        
        # Handle both form data and JSON data
        if request.content_type == 'application/json':
            import json
            data = json.loads(request.body)
            content = data.get('content')
        else:
            content = request.POST.get('content')
        
        if content and content.strip():
            comment = Comment.objects.create(
                post=post,
                author=request.user,
                content=content.strip()
            )
            
            post.comments_count += 1
            post.save()
            
            # Return comment data for AJAX requests
            if request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'comment': {
                        'id': comment.id,
                        'content': comment.content,
                        'author': comment.author.get_full_name() or comment.author.username,
                        'author_username': comment.author.username,
                        'avatar_url': comment.author.profile.avatar.url if comment.author.profile.avatar else None,
                        'created_at': comment.created_at.strftime('%B %d, %Y at %I:%M %p'),
                        'created_at_short': comment.created_at.strftime('%b %d'),
                    },
                    'comments_count': post.comments_count
                })
            else:
                messages.success(request, 'Comment added!')
        else:
            if request.content_type == 'application/json':
                return JsonResponse({'success': False, 'error': 'Comment cannot be empty.'})
            else:
                messages.error(request, 'Comment cannot be empty.')
    
    if request.content_type == 'application/json':
        return JsonResponse({'success': False, 'error': 'Invalid request'})
    else:
        return redirect('feed:home')


@login_required
def get_comments(request, post_id):
    """Get all comments for a post (API endpoint)"""
    if request.method == 'GET':
        post = get_object_or_404(Post, id=post_id)
        comments = post.comments.all().select_related('author', 'author__profile').order_by('-created_at')
        
        comments_data = []
        for comment in comments:
            comments_data.append({
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.get_full_name() or comment.author.username,
                'author_username': comment.author.username,
                'avatar_url': comment.author.profile.avatar.url if comment.author.profile.avatar else None,
                'created_at': comment.created_at.strftime('%B %d, %Y at %I:%M %p'),
                'created_at_short': comment.created_at.strftime('%b %d'),
            })
        
        return JsonResponse({
            'comments': comments_data,
            'comments_count': post.comments_count
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def edit_comment(request, comment_id):
    """Edit a comment (API endpoint)"""
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        
        # Check if user owns the comment
        if comment.author != request.user:
            return JsonResponse({'success': False, 'error': 'You can only edit your own comments.'}, status=403)
        
        # Handle JSON data
        if request.content_type == 'application/json':
            import json
            data = json.loads(request.body)
            content = data.get('content')
        else:
            content = request.POST.get('content')
        
        if content and content.strip():
            comment.content = content.strip()
            comment.save()
            
            return JsonResponse({
                'success': True,
                'comment': {
                    'id': comment.id,
                    'content': comment.content,
                }
            })
        else:
            return JsonResponse({'success': False, 'error': 'Comment cannot be empty.'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def delete_comment(request, comment_id):
    """Delete a comment (API endpoint)"""
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        
        # Check if user owns the comment
        if comment.author != request.user:
            return JsonResponse({'success': False, 'error': 'You can only delete your own comments.'}, status=403)
        
        # Get the post before deleting comment
        post = comment.post
        
        # Delete the comment
        comment.delete()
        
        # Update post comment count
        post.comments_count = max(0, post.comments_count - 1)
        post.save()
        
        return JsonResponse({
            'success': True,
            'comments_count': post.comments_count
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def save_job(request, job_id):
    """Save/unsave a job (API endpoint)"""
    if request.method == 'POST':
        job = get_object_or_404(Job, id=job_id)
        
        # Check if job is already saved
        saved_job = SavedJob.objects.filter(
            user=request.user,
            job=job
        ).first()
        
        if saved_job:
            # Unsave the job
            saved_job.delete()
            is_saved = False
            message = 'Job removed from saved.'
        else:
            # Save the job
            SavedJob.objects.create(user=request.user, job=job)
            is_saved = True
            message = 'Job saved successfully!'
        
        # Return JSON response for AJAX requests
        if request.content_type == 'application/json' or request.GET.get('ajax'):
            return JsonResponse({
                'success': True,
                'is_saved': is_saved,
                'message': message
            })
        else:
            # For form submissions, redirect with message
            if is_saved:
                messages.success(request, message)
            else:
                messages.info(request, message)
            return redirect('feed:job_detail', job_id=job_id)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def send_connection_request(request, username):
    """Send a connection request to another user"""
    to_user = get_object_or_404(User, username=username)
    
    if to_user == request.user:
        messages.error(request, 'You cannot connect with yourself.')
        return redirect('feed:profile', username=username)
    
    connection, created = Connection.objects.get_or_create(
        from_user=request.user,
        to_user=to_user
    )
    
    if created:
        messages.success(request, f'Connection request sent to {to_user.get_full_name()}!')
    else:
        messages.info(request, 'Connection request already sent.')
    
    return redirect('feed:profile', username=username)


def user_login(request):
    """User login page"""
    if request.user.is_authenticated:
        return redirect('feed:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            return redirect('feed:home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'feed/login.html')


def user_logout(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('feed:login')


def user_signup(request):
    """User registration/signup"""
    if request.user.is_authenticated:
        return redirect('feed:home')
    
    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        title = request.POST.get('title', '')
        location = request.POST.get('location', '')
        
        # Validate passwords match
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'feed/signup.html')
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Please choose a different one.')
            return render(request, 'feed/signup.html')
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered. Please use a different email.')
            return render(request, 'feed/signup.html')
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name
            )
            
            # Create user profile
            profile = user.profile
            profile.title = title
            profile.location = location
            profile.save()
            
            # Log the user in
            login(request, user)
            
            messages.success(request, f'Welcome to DocFeed, {user.first_name}! Your account has been created successfully.')
            return redirect('feed:home')
            
        except Exception as e:
            messages.error(request, 'An error occurred while creating your account. Please try again.')
    
    return render(request, 'feed/signup.html')


def network(request):
    """Network/connections page"""
    if not request.user.is_authenticated:
        return redirect('feed:login')
    
    # Get connections
    connections = Connection.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status='accepted'
    ).select_related('from_user', 'to_user')
    
    # Get pending requests
    pending_requests = Connection.objects.filter(
        to_user=request.user,
        status='pending'
    ).select_related('from_user')
    
    # Get suggested connections
    suggested = UserProfile.objects.exclude(
        user=request.user
    ).select_related('user').order_by('?')[:10]
    
    context = {
        'connections': connections,
        'pending_requests': pending_requests,
        'suggested': suggested,
    }
    
    return render(request, 'feed/network.html', context)


@login_required
def learning(request):
    """Learning modules page with competence tracking"""
    # Get learning categories with modules
    categories = LearningCategory.objects.prefetch_related('modules').all()
    
    # Get featured modules
    featured_modules = LearningModule.objects.filter(
        is_published=True, 
        is_featured=True
    ).select_related('category').order_by('-created_at')[:6]
    
    # Get user's learning progress
    user_progress = {}
    completed_modules = []
    in_progress_modules = []
    
    if request.user.is_authenticated:
        user_progress_queryset = UserProgress.objects.filter(
            user=request.user
        ).select_related('module', 'module__category')
        
        for progress in user_progress_queryset:
            user_progress[progress.module.id] = progress
            if progress.status == 'completed':
                completed_modules.append(progress.module)
            elif progress.status == 'in_progress':
                in_progress_modules.append(progress.module)
    
    # Get user's competence level and stats
    user_profile = request.user.profile
    competence_level = user_profile.competence_level
    courses_completed = user_profile.courses_completed
    
    # Calculate progress to next level
    competence_levels = ['Beginner', 'Rising Star', 'Safety Champion', 'Safety Leader', 'Safety Guru']
    current_index = competence_levels.index(competence_level) if competence_level in competence_levels else 0
    next_level = competence_levels[current_index + 1] if current_index < len(competence_levels) - 1 else None
    
    # Get available achievements
    achievements = CompetenceAchievement.objects.filter(
        competence_level__lte=competence_level
    ).order_by('required_courses')
    
    context = {
        'categories': categories,
        'featured_modules': featured_modules,
        'user_progress': user_progress,
        'completed_modules': completed_modules,
        'in_progress_modules': in_progress_modules,
        'user_profile': user_profile,
        'competence_level': competence_level,
        'courses_completed': courses_completed,
        'next_level': next_level,
        'achievements': achievements,
    }
    return render(request, 'feed/learning.html', context)


@login_required
def edit_profile(request):
    """Edit user profile"""
    if request.method == 'POST':
        # Update user basic info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        # Update profile
        profile = request.user.profile
        
        # Handle avatar upload
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        
        # Handle banner upload
        if 'banner' in request.FILES:
            profile.banner = request.FILES['banner']
        
        # Update profile fields
        profile.headline = request.POST.get('headline', '')
        profile.bio = request.POST.get('bio', '')
        profile.location = request.POST.get('location', '')
        profile.company_name = request.POST.get('company_name', '')
        profile.is_business_admin = request.POST.get('is_business_admin') == 'on'
        
        # Update social links
        profile.linkedin_url = request.POST.get('linkedin_url', '')
        profile.twitter_url = request.POST.get('twitter_url', '')
        profile.website_url = request.POST.get('website_url', '')
        
        profile.save()
        
        # Handle skills
        skills_str = request.POST.get('skills', '')
        if skills_str:
            # Clear existing skills
            profile.skills.clear()
            # Add new skills
            skill_names = [s.strip() for s in skills_str.split(',')]
            for skill_name in skill_names:
                if skill_name:
                    skill, created = Skill.objects.get_or_create(name=skill_name)
                    profile.skills.add(skill)
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('feed:profile', username=request.user.username)
    
    context = {}
    return render(request, 'feed/edit_profile.html', context)


def settings(request):
    """User settings page"""
    if not request.user.is_authenticated:
        return redirect('feed:login')
    
    if request.method == 'POST':
        section = request.POST.get('section')
        
        if section == 'profile':
            # Update user basic info
            request.user.first_name = request.POST.get('first_name', '')
            request.user.last_name = request.POST.get('last_name', '')
            request.user.email = request.POST.get('email', '')
            request.user.save()
            
            # Update profile
            profile = request.user.profile
            profile.title = request.POST.get('title', '')
            profile.location = request.POST.get('location', '')
            profile.bio = request.POST.get('bio', '')
            profile.save()
            
            messages.success(request, 'Profile settings updated successfully!')
            
        elif section == 'privacy':
            # Update privacy settings
            profile = request.user.profile
            profile.is_private = request.POST.get('profile_visibility') == 'private'
            profile.auto_accept_connections = request.POST.get('auto_accept_connections') == 'on'
            profile.save()
            
            messages.success(request, 'Privacy settings updated successfully!')
            
        elif section == 'notifications':
            # Update notification settings (you can add notification preferences to UserProfile model)
            messages.success(request, 'Notification settings updated successfully!')
            
        elif section == 'preferences':
            # Update user preferences
            profile = request.user.profile
            
            # Update theme
            theme = request.POST.get('theme', 'light')
            profile.theme = theme
            profile.save()
            
            messages.success(request, 'Preferences updated successfully!')
    
    context = {
        'user': request.user,
    }
    return render(request, 'feed/settings.html', context)


def delete_account(request):
    """Delete user account"""
    if not request.user.is_authenticated:
        return redirect('feed:login')
    
    if request.method == 'POST':
        # Delete user account
        request.user.delete()
        messages.success(request, 'Your account has been deleted successfully.')
        return redirect('feed:login')
    
    return redirect('feed:settings')


@login_required
def save_post(request, post_id):
    """Save a post to user's saved posts"""
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        
        # Check if user has already saved this post
        saved_post, created = SavedPost.objects.get_or_create(
            user=request.user,
            post=post
        )
        
        if created:
            message = 'Post saved successfully!'
            status = 'success'
        else:
            message = 'Post was already saved!'
            status = 'info'
        
        # Return JSON response for AJAX requests
        if request.content_type == 'application/json' or request.GET.get('ajax'):
            return JsonResponse({
                'success': True,
                'message': message,
                'status': status
            })
        else:
            # For form submissions, redirect with message
            messages.success(request, message)
            return redirect('feed:home')
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def saved_posts(request):
    """Display user's saved posts"""
    # Get user's saved posts ordered by save date (most recent first)
    saved_posts = SavedPost.objects.filter(user=request.user).select_related('post__author__profile').order_by('-saved_at')
    
    # Extract the actual posts from saved posts
    posts = [saved_post.post for saved_post in saved_posts]
    
    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    
    context = {
        'posts': posts,
        'page_title': 'Saved Posts',
        'is_saved_posts_page': True,
    }
    
    return render(request, 'feed/saved_posts.html', context)


@login_required
def unsave_post(request, post_id):
    """Unsave a post from user's saved posts"""
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        
        # Find and delete the saved post
        try:
            saved_post = SavedPost.objects.get(user=request.user, post=post)
            saved_post.delete()
            message = 'Post unsaved successfully!'
            success = True
        except SavedPost.DoesNotExist:
            message = 'Post was not saved.'
            success = True  # Still consider it a success since the goal is achieved
        
        # Return JSON response for AJAX requests
        if request.content_type == 'application/json' or request.GET.get('ajax'):
            return JsonResponse({
                'success': success,
                'message': message
            })
        else:
            # For form submissions, redirect with message
            messages.success(request, message)
            return redirect('feed:saved_posts')
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)
