from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from models import db,  Quiz, Score

user_bp = Blueprint('user', __name__)

@user_bp.route('/user_dashboard')
@login_required
def user_dashboard():
   
    if current_user.is_admin:
        flash("Access denied. Users only.", "danger")
        return redirect(url_for('auth.login'))  

    return render_template('user_dashboard.html')

@user_bp.route('/quizzes')
@login_required
def quizzes():
    quizzes = Quiz.query.all()  
    return render_template('quizzes.html', quizzes=quizzes, current_user=current_user)

@user_bp.route('/quiz/<int:quiz_id>')
@login_required
def view_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    return render_template('quiz_details.html', quiz=quiz)

@user_bp.route('/quiz/start/<int:quiz_id>')
@login_required
def start_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions 
    return render_template('start_quiz.html', quiz=quiz, questions=questions)

@user_bp.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
@login_required
def submit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions  # Fetch all questions for this quiz
    score = 0  

    for question in questions:
        selected_option = request.form.get(f'question_{question.id}')
        if selected_option == question.correct_answer:
            score += 1  

    # Store the result in the database
    new_score = Score(user_id=current_user.user_id, quiz_id=quiz_id, score=score)
    db.session.add(new_score)
    db.session.commit()

    flash(f"Quiz completed! Your score: {score}/{len(questions)}", "success")
    return redirect(url_for('quiz_scores'))

@user_bp.route('/quiz_scores')
@login_required
def quiz_scores():
    scores = Score.query.filter_by(user_id=current_user.user_id).all()
    return render_template('quiz_scores.html', scores=scores)
