from flask import Blueprint, render_template, flash, redirect, url_for, request, session
from flask_login import login_required, current_user
from models import db,  Quiz, Score, Subject, Chapter
from datetime import datetime , timedelta
from sqlalchemy import func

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
    
    # Prevent users from starting a future quiz
    if quiz.date_of_quiz > today:
        flash("This quiz is not available yet. Please check the scheduled date.", "warning")
        return redirect(url_for("user.quizzes"))

    # Convert HH:MM format to total minutes
    try:
        hours, minutes = map(int, quiz.time_duration.split(':'))  # Extract hours & minutes
        total_minutes = (hours * 60) + minutes  # Convert to total minutes
    except ValueError:
        flash("Invalid quiz duration format. Please contact admin.", "danger")
        return redirect(url_for("user.quizzes"))

    # Reset session values for each quiz attempt
    session['quiz_start_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    session['quiz_end_time'] = (datetime.now() + timedelta(minutes=total_minutes)).strftime('%Y-%m-%d %H:%M:%S')

    return render_template('start_quiz.html', quiz=quiz, questions=questions, quiz_end_time=session['quiz_end_time'])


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
def user_search():
    
    search_term = request.args.get("query", "").strip()
    results = []

    if search_term:
        
        quizzes = Quiz.query.filter(Quiz.name.ilike(f"%{search_term}%")).all()
        for quiz in quizzes:
            results.append({
                "name": quiz.name,
                "type": "Quiz",
                "description": f"Chapter: {quiz.chapter.name}, Date: {quiz.date_of_quiz}",
                "url": url_for("user.view_quiz", quiz_id=quiz.quiz_id)
            })

        # will Show all quizzes under the searched subject
        subjects = Subject.query.filter(Subject.name.ilike(f"%{search_term}%")).all()
        for subject in subjects:
            related_quizzes = Quiz.query.join(Chapter).filter(Chapter.subject_id == subject.subject_id).all()
            if related_quizzes:
                for quiz in related_quizzes:
                    results.append({
                        "name": f"{subject.name} - {quiz.name}",
                        "type": "Quiz (Subject Related)",
                        "description": f"Chapter: {quiz.chapter.name}, Date: {quiz.date_of_quiz}",
                        "url": url_for("user.view_quiz", quiz_id=quiz.quiz_id)
                    })
            else:
                results.append({
                    "name": subject.name,
                    "type": "Subject",
                    "description": "No quizzes available.",
                    "url": "#"
                })


    return render_template("user_search.html", results=results, query=search_term)


@user_bp.route('/summary')
@login_required
def user_summary():
    user_id = current_user.user_id 

    # Fetch user-specific quiz stats
    total_attempts = Score.query.filter_by(user_id=user_id).count()
    highest_score = db.session.query(func.max(Score.total_score))\
        .filter(Score.user_id == user_id).scalar() or 0
    average_score = db.session.query(func.avg(Score.total_score))\
        .filter(Score.user_id == user_id).scalar() or 0

    # Get subject-wise attempts and scores for the logged-in user
    subjects = []
    attempts = []
    scores = []

    all_subjects = Subject.query.all()
    for subject in all_subjects:
        subject_name = subject.name

        total_attempts_subject = db.session.query(func.count(Score.score_id))\
            .join(Quiz, Score.quiz_id == Quiz.quiz_id)\
            .join(Chapter, Quiz.chapter_id == Chapter.chapter_id)\
            .filter(Chapter.subject_id==subject.subject_id, Score.user_id == user_id)\
            .scalar() or 0

        highest_score_subject = db.session.query(func.max(Score.total_score))\
            .join(Quiz,Score.quiz_id == Quiz.quiz_id)\
            .join(Chapter, Quiz.chapter_id == Chapter.chapter_id)\
            .filter(Chapter.subject_id == subject.subject_id, Score.user_id == user_id)\
            .scalar() or 0

        subjects.append(subject_name)
        attempts.append(total_attempts_subject)
        scores.append(highest_score_subject)

    return render_template("user_summary.html", 
                           total_attempts=total_attempts, 
                           highest_score=highest_score, 
                           average_score=round(average_score, 2),
                           subjects=subjects, 
                           attempts=attempts, 
                           scores=scores)
