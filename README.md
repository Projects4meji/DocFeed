# DocFeed - LinkedIn-Style Professional Network

A LinkedIn-inspired professional networking platform for DocRide, focused on safety professionals. Built with Django and featuring a modern teal-orange color scheme.

## 🎯 Project Overview

DocFeed is a comprehensive professional networking platform that allows safety professionals to learn, share, connect, and find opportunities within the DocRide ecosystem.

### ✨ Key Features

#### 1. **User Profiles with Competence System**
- **5-tier Competence System**: Beginner, Rising Star, Safety Champion, Safety Leader, Safety Guru
- Profile analytics (views, impressions, connections)
- Skills showcase with badges and achievements
- Work experience timeline
- Learning progress tracking
- Business admin capabilities for job posting

#### 2. **Social Feed & Media Sharing**
- Create posts with rich text content
- **Multi-media support**: Upload multiple images (1-5) per post
- Video uploads with thumbnail support
- Like, Comment, and Share functionality
- **Interactive Image Gallery**: Lightbox viewer with navigation controls
- Real-time engagement tracking
- Public/private post visibility

#### 3. **Job Board**
- **Job Posting** (for business admins):
  - Comprehensive job details with company information
  - Required skills matching and salary range specification
  - Multiple job types (Full-time, Part-time, Contract, Internship)
  - Experience level filtering
- **Job Applications**: One-click apply system with tracking
- **Advanced Search**: Keyword, location, job type, and experience filtering

#### 4. **Networking & Connections**
- Send and manage connection requests
- Network growth tracking
- Recommended profiles and discovery
- Connection status management

#### 5. **Profile Management**
- **Profile Images**: Avatar and cover banner uploads with hover effects
- **Professional Information**: Headlines, bio, skills, social links
- **Edit Profile Feature**: Comprehensive profile editing with real-time previews
- Profile strength indicators and optimization tips

## 🛠️ Tech Stack

- **Backend**: Django 5.2.6
- **Database**: SQLite (development) - easily upgradeable to PostgreSQL
- **Frontend**: HTML, CSS with custom teal-orange theme
- **JavaScript**: Vanilla JS for interactivity
- **Icons**: Font Awesome 6.4.0
- **Fonts**: Google Fonts (Inter)

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone and navigate to the project**:
   ```bash
   cd individualFeed
   ```

2. **Set up virtual environment**:
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # Mac/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up database**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser**:
   ```bash
   python manage.py createsuperuser
   # Or double-click: create_superuser.bat (Windows)
   ```

6. **Start development server**:
   ```bash
   python manage.py runserver
   # Or double-click: start_server.bat (Windows)
   ```

7. **Access the application**:
   - **Main Feed**: http://localhost:8000/
   - **Admin Panel**: http://localhost:8000/admin/
   - **Jobs**: http://localhost:8000/jobs/

### Initial Setup via Admin Panel

1. **Create Test Users**: Go to Admin → Users → Add User
2. **Set Up Profiles**: Configure competence levels, skills, and business admin status
3. **Add Skills**: Create skills like "ISO 45001", "Risk Assessment", "Safety Auditing"
4. **Create Sample Content**: Posts with images and job postings

## 📁 Project Structure

```
individualFeed/
├── docfeed/                  # Django project configuration
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration
├── feed/                     # Main application
│   ├── models.py            # Database models (15 total)
│   ├── views.py             # View functions (15+ views)
│   ├── urls.py              # App URL patterns
│   ├── admin.py             # Admin configuration
│   └── migrations/          # Database migrations
├── templates/                # HTML templates
│   ├── base.html            # Base template
│   └── feed/                # Feed app templates
│       ├── home.html        # Main feed page
│       ├── profile.html     # User profile page
│       ├── edit_profile.html # Profile editing
│       ├── jobs.html        # Job listings
│       ├── job_detail.html  # Job detail page
│       ├── login.html       # Login page
│       ├── network.html     # Network page
│       └── learning.html    # Learning page
├── static/                   # Static files
│   ├── css/styles.css       # Main stylesheet
│   ├── js/                  # JavaScript files
│   └── images/              # Image assets
├── media/                    # User uploads
│   ├── posts/               # Post images/videos
│   ├── profiles/            # Profile avatars/banners
│   └── jobs/                # Job-related uploads
├── requirements.txt          # Python dependencies
├── manage.py                # Django management script
├── start_server.bat         # Easy server start (Windows)
└── create_superuser.bat     # Easy admin creation (Windows)
```

## 🗄️ Database Models

**Core Models (15 total)**:
- **UserProfile** - Extended user profiles with competence levels
- **Skill** - Skills database with tagging
- **Badge** - Achievement badges
- **Experience** - Work experience records
- **Post** - User posts with multi-media support
- **PostImage** - Multiple images per post
- **PostVideo** - Video attachments
- **PostLike** - Like tracking
- **Comment** - Post comments
- **Job** - Job postings
- **JobApplication** - Application tracking
- **SavedJob** - Saved jobs feature
- **Company** - Company profiles
- **Connection** - Network connections
- **Notification** - User notifications

## 🎨 Design & UI Features

### Color Scheme
- **Primary Teal**: #0f6e6c, #129e9a
- **Accent Orange**: #ff7a1a, #ff8a3d
- **Neutral Colors**: Ink shades for text and backgrounds

### UI/UX Features
- Responsive 3-column layout (adapts to mobile)
- Smooth animations and transitions
- Modern card-based design
- Interactive image gallery with lightbox
- Hover effects and professional styling
- Font Awesome icons throughout

## 🔌 API Endpoints

### Main Pages
- `GET /` - Home feed
- `GET /profile/<username>/` - User profile
- `GET /jobs/` - Job listings
- `GET /jobs/<id>/` - Job details
- `GET /network/` - Network page
- `GET /learning/` - Learning page

### Post Management
- `POST /posts/create/` - Create post
- `POST /posts/<id>/like/` - Like/unlike post (AJAX)
- `POST /posts/<id>/comment/` - Add comment
- `POST /posts/<id>/save/` - Save post

### Job Management
- `POST /jobs/create/` - Create job posting
- `POST /jobs/<id>/apply/` - Apply for job

### Profile Management
- `GET/POST /edit-profile/` - Edit profile

## 🎯 Feature Highlights

### Edit Profile Feature
- **Image Uploads**: Profile picture and cover banner with hover effects
- **Professional Info**: Headlines, bio, skills, social links
- **Real-time Preview**: See changes before saving
- **Profile Strength**: Completeness indicators and optimization tips

### Image Gallery Feature
- **Lightbox Viewer**: Click images to view in fullscreen
- **Navigation**: Arrow buttons and keyboard controls (← →)
- **Touch Support**: Swipe gestures for mobile
- **Counter**: Shows current position in image set
- **Smooth Animations**: Professional transitions and effects

## ⚙️ Configuration

### Dependencies
```txt
Django==5.2.6
Pillow==11.3.0
asgiref==3.9.2
sqlparse==0.5.3
tzdata==2025.2
```

### Environment Variables (Production)
- `SECRET_KEY` - Django secret key
- `DEBUG=False` - Production mode
- `ALLOWED_HOSTS` - Allowed hostnames
- Database configuration for PostgreSQL

## 🧪 Testing & Development

### Testing Checklist
- ✅ User authentication and profiles
- ✅ Post creation with multiple images
- ✅ Image gallery and lightbox functionality
- ✅ Job posting and applications
- ✅ Network connections
- ✅ Profile editing with image uploads
- ✅ Responsive design across devices

### Common Issues & Solutions
- **Static files not loading**: Run `python manage.py collectstatic` (production)
- **Images not uploading**: Check `media/` directory permissions
- **Login issues**: Ensure user accounts are created first

## 🔐 Security Notes

- Change `SECRET_KEY` in production settings
- Set `DEBUG = False` for production
- Configure proper `ALLOWED_HOSTS`
- Use environment variables for sensitive data
- Enable HTTPS in production
- Set up proper database (PostgreSQL) for production

## 🚀 Future Enhancements

- Learning modules integration
- Direct messaging system
- Advanced notification system
- Real-time updates with WebSockets
- Email notifications
- Social login (Google, LinkedIn)
- Advanced analytics dashboard
- Mobile app development

## 📚 Documentation

This README consolidates information from multiple documentation files:
- Project overview and technical specifications
- Setup and installation guides
- Feature documentation (Edit Profile, Image Gallery)
- API endpoints and database structure

## 📞 Support

For issues or questions, contact the development team.

---

**Version**: 1.0.0  
**Framework**: Django 5.2.6  
**Database**: SQLite (dev) / PostgreSQL (prod)  
**Last Updated**: January 2025  
**Developed by**: DocRide Development Team