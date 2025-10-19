@echo off
echo.
echo ===============================================
echo   DocRide Feed - Create Superuser
echo ===============================================
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Creating superuser account...
echo Please follow the prompts below:
echo.

python manage.py createsuperuser

echo.
echo Superuser created successfully!
echo You can now login to the admin panel at: http://localhost:8000/admin/
echo.

pause

