from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from models import db,  Quiz, Score, Subject, Chapter
from datetime import datetime

user_bp = Blueprint('user', __name__)

@user_bp.route('/user_dashboard')
@login_required
def user_dashboard():
   
    if current_user.is_admin:
        return redirect(url_for('auth.login'))  

    return render_template('user_dashboard.html')

@user_bp.route('/quizzes')
@login_required
def quizzes():
    quizzes = Quiz.query.all()  
    today = datetime.today().date()
    return render_template('quizzes.html', quizzes=quizzes, current_user=current_user, current_date=today)

@user_bp.route('/quiz/<int:quiz_id>')
@login_required
def view_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    chapter = quiz.chapter
    subject = chapter.subject
    return render_template('quiz_details.html', quiz=quiz , chapter=chapter , subject=subject)

@user_bp.route('/quiz/start/<int:quiz_id>')
@login_required
def start_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions 
    today = datetime.today().date()
    
    if quiz.date_of_quiz > today:
        flash(" This quiz is not available yet. Please check the scheduled date.", "warning")
        return redirect(url_for("user.quizzes"))
    
    return render_template('start_quiz.html', quiz=quiz, questions=questions, current_date=today)

@user_bp.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
@login_required
def submit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions  
    score = 0  
    current_time = datetime.now()
    feedback = []

    for question in questions:
        selected_option = request.form.get(f'question_{question.question_id}')
        print(f"Question ID: {question.question_id}, Selected Option: {selected_option}, Correct Option: {question.correct_option}")

        is_correct = selected_option and selected_option.upper() == question.correct_option.upper()
        if is_correct:
            score += 1  
        feedback.append({
            "question": question.question_statement,
            "selected_option": selected_option,
            "correct_option": question.correct_option,
            "is_correct": is_correct
        })
   
    new_score = Score(user_id=current_user.user_id, quiz_id=quiz_id, time_stamp_of_attempt=current_time, total_score=score)
    db.session.add(new_score)
    db.session.commit()
    

    flash(f"Quiz completed! Your score: {score}/{len(questions)}", "success")
    return render_template('feedback.html', feedback=feedback, score=score, total_questions=len(questions))

@user_bp.route('/quiz_feedback/<int:quiz_id>')
@login_required
def quiz_feedback(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions  
    score = request.args.get('score', type=int)

    feedback = []
    for question in questions:
       
        selected_option = request.form.get(f'question_{question.question_id}')
        is_correct = selected_option and selected_option.upper() == question.correct_option.upper()
        feedback.append({
            "question": question.question_statement,
            "selected_option": selected_option,
            "correct_option": question.correct_option,
            "is_correct": is_correct
        })

    total_questions = len(questions)
    return render_template('feedback.html', feedback=feedback, score=score, total_questions=total_questions)


@user_bp.route('/quiz_scores')
@login_required
def quiz_scores():
    scores = Score.query.filter_by(user_id=current_user.user_id).all()
    return render_template('quiz_scores.html', total_score=scores)

@user_bp.route("/search", methods=["GET"])
@login_required
def search():
    """Handles search functionality for quizzes, subjects, and scores."""
    
    search_term = request.args.get("query", "").strip()
    category = request.args.get("filter_by", "quiz")
    results = []

    if search_term:
        if category == "quiz":
            results = Quiz.query.filter(Quiz.name.ilike(f"%{search_term}%")).all()
        elif category == "subject":
            results = Subject.query.filter(Subject.name.ilike(f"%{search_term}%")).all()
        elif category == "chapter":
            results = Chapter.query.filter(Chapter.name.ilike(f"%{search_term}%")).all()
        elif category == "score":
            results = Score.query.filter(Score.user_id == current_user.user_id, Score.total_score == search_term).all()

    return render_template("user_dashboard.html", results=results, search_term=search_term, category=category)
@user_bp.route('/summary')
@login_required
def user_summary():
    """Fetch user's quiz performance summary and recent attempts."""

    # Count how many quizzes the user has attempted
    total_attempts = Score.query.filter_by(user_id=current_user.user_id).count()

    # Retrieve the most recent 5 quiz scores, sorted by latest attempt
    recent_scores = (
        Score.query.filter_by(user_id=current_user.user_id)
        .order_by(Score.time_stamp_of_attempt.desc())
        .limit(5)
        .all()
    )

    # Compute the overall average score for the user
    all_scores = [score.total_score for score in Score.query.filter_by(user_id=current_user.user_id).all()]
    avg_score = round(sum(all_scores) / len(all_scores), 2) if all_scores else 0

    # Process data for visualization
    quiz_labels = [score.quiz.name for score in recent_scores]
    quiz_scores = [score.total_score for score in recent_scores]
    

    return render_template(
        'user_summary.html',
        total_attempts=total_attempts,
        avg_score=avg_score,
        quiz_labels=quiz_labels,  
        quiz_scores=quiz_scores,  
    )

