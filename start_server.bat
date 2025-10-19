@echo off
cls
echo.
echo ===============================================
echo   DocRide FEED (individualFeed) - Server
echo ===============================================
echo.
echo Project: DocFeed (LinkedIn-style Feed)
echo Location: individualFeed folder
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting Django development server...
echo.
echo ===============================================
echo   DOCFEED is now running at:
echo   - Main Feed: http://localhost:8000/
echo   - Admin Panel: http://localhost:8000/admin/
echo   - Jobs Board: http://localhost:8000/jobs/
echo   - Edit Profile: http://localhost:8000/edit-profile/
echo ===============================================
echo.
echo Press Ctrl+C to stop the server
echo.

python manage.py runserver

pause

