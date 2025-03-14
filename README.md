# Quiz App

A Flask-based quiz application that allows users to attempt quizzes, track scores, and provides an admin panel for quiz management.

Features :
User Registration & Login
Role-Based Access (Admin & User)
Create, Edit, and Delete Quizzes (Admin)
Attempt Quizzes & View Scores (User)
Search for Quizzes, Subjects, and Chapters
User Performance Tracking (Total Attempts, Best Score, Last Active)
Admin Dashboard with Analytics

Technologies Used :
Backend: Flask (Python), Flask-SQLAlchemy, Flask-Login
Frontend: HTML, CSS, Bootstrap, Jinja2
Database: SQLite
Visualization: Chart.js

Installation & Setup :

1.Clone the Repository:

git clone <repository-link>
cd <project-folder>

2.Install the Dependencies:
pip install -r requirements.txt

3. Set Up the Database:
   python
   > > > from app import db
   > > > db.create_all()
   > > > exit()

4.Run The Application in the terminal:
write python app.py

Open http://127.0.0.1:5000/ in browser.

Admin Login Details
(Default Admin User)

Username: adminusername
Password: adminpass
