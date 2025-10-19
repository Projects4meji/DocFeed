from django.urls import path
from . import views

app_name = 'feed'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('network/', views.network, name='network'),
    path('learning/', views.learning, name='learning'),
    
    # Jobs
    path('jobs/', views.jobs, name='jobs'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),
    path('jobs/<int:job_id>/withdraw/', views.withdraw_application, name='withdraw_application'),
    path('jobs/<int:job_id>/save/', views.save_job, name='save_job'),
    path('jobs/create/', views.create_job, name='create_job'),
    
    # Posts
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:post_id>/like/', views.like_post, name='like_post'),
    path('posts/<int:post_id>/comment/', views.comment_post, name='comment_post'),
    path('posts/<int:post_id>/save/', views.save_post, name='save_post'),
    path('posts/<int:post_id>/unsave/', views.unsave_post, name='unsave_post'),
    path('posts/<int:post_id>/comments/', views.get_comments, name='get_comments'),
    path('posts/comments/<int:comment_id>/edit/', views.edit_comment, name='edit_comment'),
    path('posts/comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('saved-posts/', views.saved_posts, name='saved_posts'),
    
    # Connections
    path('connect/<str:username>/', views.send_connection_request, name='send_connection_request'),
    
    # Auth
    path('login/', views.user_login, name='login'),
    path('signup/', views.user_signup, name='signup'),
    path('logout/', views.user_logout, name='logout'),
    
    # Settings
    path('settings/', views.settings, name='settings'),
    path('delete-account/', views.delete_account, name='delete_account'),
]

