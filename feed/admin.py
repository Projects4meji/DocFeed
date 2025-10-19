from django.contrib import admin
from .models import (
    UserProfile, Skill, Badge, Experience,
    Post, PostImage, PostVideo, PostLike, Comment,
    Job, JobApplication, SavedJob,
    Company, Connection, Notification
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'competence_level', 'is_verified', 'is_business_admin', 'profile_views', 'created_at']
    list_filter = ['competence_level', 'is_verified', 'is_business_admin', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'headline', 'company_name']
    filter_horizontal = ['skills', 'badges']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('User', {
            'fields': ('user', 'avatar', 'banner')
        }),
        ('Basic Info', {
            'fields': ('headline', 'bio', 'location', 'company_name')
        }),
        ('Competence & Learning', {
            'fields': ('competence_level', 'courses_completed', 'certifications_earned', 'achievements_count')
        }),
        ('Profile Stats', {
            'fields': ('profile_views', 'post_impressions', 'connections_count')
        }),
        ('Verification & Business', {
            'fields': ('is_verified', 'is_business_admin')
        }),
        ('Skills & Badges', {
            'fields': ('skills', 'badges')
        }),
        ('Social Links', {
            'fields': ('linkedin_url', 'twitter_url', 'website_url')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'created_at']
    search_fields = ['name']


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'company', 'start_date', 'end_date', 'is_current']
    list_filter = ['is_current', 'start_date']
    search_fields = ['user__username', 'title', 'company']


class PostImageInline(admin.TabularInline):
    model = PostImage
    extra = 1


class PostVideoInline(admin.TabularInline):
    model = PostVideo
    extra = 1


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['author', 'content_preview', 'likes_count', 'comments_count', 'is_public', 'is_featured', 'created_at']
    list_filter = ['is_public', 'is_featured', 'created_at']
    search_fields = ['author__username', 'content']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [PostImageInline, PostVideoInline]
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'post__content']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'content_preview', 'likes_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['author__username', 'content', 'post__content']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'size', 'location', 'is_verified', 'admin', 'created_at']
    list_filter = ['is_verified', 'industry', 'created_at']
    search_fields = ['name', 'industry', 'location']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company_name', 'location', 'job_type', 'experience_level', 'posted_by', 'is_active', 'is_featured', 'applicants_count', 'created_at']
    list_filter = ['job_type', 'experience_level', 'is_active', 'is_featured', 'created_at']
    search_fields = ['title', 'company_name', 'location', 'description']
    filter_horizontal = ['required_skills']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['created_at', 'updated_at']


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'status', 'applied_at', 'updated_at']
    list_filter = ['status', 'applied_at']
    search_fields = ['applicant__username', 'job__title', 'job__company_name']
    readonly_fields = ['applied_at', 'updated_at']


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ['user', 'job', 'saved_at']
    list_filter = ['saved_at']
    search_fields = ['user__username', 'job__title']


@admin.register(Connection)
class ConnectionAdmin(admin.ModelAdmin):
    list_display = ['from_user', 'to_user', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['from_user__username', 'to_user__username']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title', 'message']
