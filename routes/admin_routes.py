from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from models import db, User, Subject, Chapter, Quiz, Question, Score
from datetime import datetime
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        return redirect(url_for('auth.login'))  
    
   # Fetch the 5 most recent quizzes
    recent_quizzes = Quiz.query.order_by(Quiz.quiz_id.desc()).limit(5).all()
    
    # Fetch the 5 most recent user quiz attempts
    recent_attempts = Score.query.order_by(Score.time_stamp_of_attempt.desc()).limit(5).all()

    return render_template('admin_dashboard.html', recent_quizzes=recent_quizzes, recent_attempts=recent_attempts)

# CRUD for Subjects

@admin_bp.route('/subjects', methods=['GET'])
@login_required
def subjects():
    subjects = Subject.query.all()
    return render_template('subjects.html', subjects=subjects)

@admin_bp.route('/subject/create', methods=['GET', 'POST'])
@login_required
def create_subject():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        if not name or not description:
            flash('Please fill out all fields', 'danger')
            return redirect(url_for('admin.create_subject'))
        new_subject = Subject(name=name, description=description)
        db.session.add(new_subject)
        db.session.commit()
        flash('Subject created successfully!', 'success')
        return redirect(url_for('admin.subjects'))
    
    # Rendering  a form template that can be reused for add or edit
    return render_template(
        'subject_form.html',
        form_action=url_for('admin.create_subject'),
        form_title="Create New Subject",
        submit_button_text="Create",
        subject=None,              
        subjects=Subject.query.all() 
    )

@admin_bp.route('/subject/edit/<int:subject_id>', methods=['GET', 'POST'])
@login_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if request.method == 'POST':
        subject.name = request.form.get('name')
        subject.description = request.form.get('description')
        db.session.commit()
        flash('Subject updated successfully!', 'success')
        return redirect(url_for('admin.subjects'))
    
    return render_template(
        'subject_form.html',
        form_action=url_for('admin.edit_subject', subject_id=subject.subject_id),
        form_title="Edit Subject",
        submit_button_text="Update",
        subject=subject
    )

@admin_bp.route('/subject/<int:subject_id>/chapters')
def view_chapters(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    return render_template('chapters.html', subject=subject, chapters=chapters)

@admin_bp.route('/subject/delete/<int:subject_id>', methods=['POST'])
@login_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    db.session.delete(subject) 
    db.session.commit()

    flash('Subject deleted successfully!', 'success')
    return redirect(url_for('admin.subjects'))

# CRUD for Chapters
@admin_bp.route("/chapters")
@admin_bp.route("/chapters/<int:subject_id>")
def all_chapters(subject_id=None):
    if subject_id:
        chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    else:
        chapters = Chapter.query.all()  # Show all chapters when accessed directly
    subjects = Subject.query.options(db.joinedload(Subject.chapters)).all()  # Load subjects & chapters
    return render_template("chapters.html", chapters=chapters, subjects=subjects)

@admin_bp.route('/chapters/<int:chapter_id>')
def view_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return render_template('chapters.html', chapter=chapter, quizzes=quizzes)


@admin_bp.route('/chapter/create', methods=['GET', 'POST'])
@login_required
def create_chapter():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        subject_id = request.form.get('subject_id')  
          
        if not name or not description or not subject_id:
            flash('Please fill out all fields', 'danger')
            return redirect(url_for('admin.create_chapter'))

        new_chapter = Chapter(name=name, description=description, subject_id=subject_id)
        db.session.add(new_chapter)
        db.session.commit()

        flash('Chapter created successfully!', 'success')
        return redirect(url_for('admin.subjects')) 

    subjects = Subject.query.all()  
    return render_template(
        'chapter_form.html',
        form_action=url_for('admin.create_chapter'),
        form_title="Create New Chapter",
        submit_button_text="Create",
        subjects=subjects  
    )

@admin_bp.route('/chapter/edit/<int:chapter_id>', methods=['GET', 'POST'])
@login_required
def edit_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    subjects = Subject.query.all()

    if request.method == 'POST':
        chapter.name = request.form.get('name')
        chapter.description = request.form.get('description')
        db.session.commit()
        flash('Chapter updated successfully!', 'success')
        return redirect(url_for('admin.subjects', subject_id=chapter.subject_id))

    return render_template(
        'chapter_form.html',
        form_action=url_for('admin.edit_chapter', chapter_id=chapter.chapter_id),
        form_title="Edit Chapter",
        submit_button_text="Update",
        chapter=chapter,
        subjects=subjects
    )
@admin_bp.route('/delete_chapter/<int:chapter_id>', methods=['POST'])
@login_required
def delete_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    db.session.delete(chapter)
    db.session.commit()
    flash('Chapter and its associated quizzes deleted successfully!', 'success')
    return redirect(url_for('admin.subjects'))

@admin_bp.route('/chapter/<int:chapter_id>/quizzes', methods=['GET'])
@login_required
def view_quizzes(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    if not chapter:
        flash('Chapter not found!', 'danger')
        return redirect(url_for('admin.view_chapters'))

    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return render_template('quiz.html', chapter=chapter, quizzes=quizzes)


 #CRUD FOR QUIZ
 
@admin_bp.route('/admin/quiz', methods=['GET'])
@login_required
def all_quiz():
    quizzes = Quiz.query.join(Chapter).join(Subject).all()
    
    return render_template('quiz.html', quizzes=quizzes)

@admin_bp.route('/quiz/create', methods=['GET', 'POST'])
@login_required
def create_quiz():
    if request.method == 'POST':
        name = request.form.get('name')
        date_of_quiz = request.form.get('date_of_quiz')
        time_duration = request.form.get('time_duration')
        remarks = request.form.get('remarks')
        chapter_id = request.form.get('chapter_id')
        
        try:
            date_of_quiz = datetime.strptime(date_of_quiz, '%Y-%m-%d').date()  # Convert string to date
        except ValueError:
            flash('Invalid date format, please use YYYY-MM-DD', 'danger')
            return redirect(url_for('admin.create_quiz'))

        if not name or not date_of_quiz or not time_duration or not chapter_id:
            flash("Please fill out all required fields!", "danger")
            return redirect(url_for('admin.create_quiz'))

        new_quiz = Quiz(
            name=name,
            date_of_quiz=date_of_quiz,
            time_duration=time_duration,
            remarks=remarks,
            chapter_id=chapter_id
        )
        db.session.add(new_quiz)
        db.session.commit()

        flash("Quiz created successfully!", "success")
        return redirect(url_for('admin.all_quiz'))  


    chapters = Chapter.query.all()

    return render_template(
        'quiz_form.html',
        form_action=url_for('admin.create_quiz'),
        form_title="Create New Quiz",
        submit_button_text="Create",
        chapters=chapters
    )

@admin_bp.route('/quiz/delete/<int:quiz_id>', methods=['POST'])
@login_required
def delete_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz:
        db.session.delete(quiz)
        db.session.commit()
        flash('Quiz deleted successfully!', 'danger')
    return redirect(url_for('admin.all_quiz'))

@admin_bp.route('/quiz/edit/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)  
    chapters = Chapter.query.all()  

    if request.method == 'POST':
      
        quiz.name = request.form.get('name')
        date_of_quiz = request.form.get('date_of_quiz')  
        time_duration = request.form.get('time_duration')
        remarks = request.form.get('remarks')
        chapter_id = request.form.get('chapter_id')
      
        try:
            date_of_quiz = datetime.strptime(date_of_quiz, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format, please use YYYY-MM-DD', 'danger')
            return redirect(url_for('admin.edit_quiz', quiz_id=quiz.quiz_id))
     
        quiz.date_of_quiz = date_of_quiz
        quiz.time_duration = time_duration
        quiz.remarks = remarks
        quiz.chapter_id = chapter_id 

        db.session.commit()

        flash('Quiz updated successfully!', 'success')
        return redirect(url_for('admin.all_quiz', chapter_id=quiz.chapter_id)) 

    return render_template(
        'quiz_form.html',
        form_action=url_for('admin.edit_quiz', quiz_id=quiz.quiz_id),
        form_title="Edit Quiz",
        submit_button_text="Update",
        quiz=quiz,  
        chapters=chapters 
    )

# CRUD for Questions

@admin_bp.route('/quiz/<int:quiz_id>/questions', methods=['GET'])
@login_required
def view_questions(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    return render_template('questions.html', quiz=quiz, questions=questions)

@admin_bp.route('/quiz/<int:quiz_id>/question/create', methods=['GET', 'POST'])
@login_required
def create_question(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if request.method == 'POST':
        question_statement = request.form.get('question_statement')
        option1 = request.form.get('option1')
        option2 = request.form.get('option2')
        option3 = request.form.get('option3')
        option4 = request.form.get('option4')
        correct_option = request.form.get('correct_option')
        
        if question_statement and correct_option:
            new_question = Question(
                quiz_id=quiz_id,
                question_statement=question_statement,
                option1=option1,
                option2=option2,
                option3=option3,
                option4=option4,
                correct_option=correct_option
            )
            db.session.add(new_question)
            db.session.commit()
            flash('Question created successfully!', 'success')
            return redirect(url_for('admin.view_questions', quiz_id=quiz_id))
    
    return render_template('question_form.html', quiz=quiz, question=None)

@admin_bp.route('/question/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz = question.quiz  # Get the associated quiz
    
    if request.method == 'POST':
        question.question_statement = request.form.get('question_statement')
        question.option1 = request.form.get('option1')
        question.option2 = request.form.get('option2')
        question.option3 = request.form.get('option3')
        question.option4 = request.form.get('option4')
        question.correct_option = request.form.get('correct_option')
        
        db.session.commit()
        flash('Question updated successfully!', 'success')
        return redirect(url_for('admin.view_questions', quiz_id=quiz.quiz_id))
    
    return render_template('question_form.html', quiz=quiz, question=question)

@admin_bp.route('/question/<int:question_id>/delete', methods=['POST'])
@login_required
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz_id = question.quiz_id
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'danger')
    return redirect(url_for('admin.view_questions', quiz_id=quiz_id))


# View all users
@admin_bp.route("/admin/users")
def list_users():
    users = User.query.all()
    return render_template("users.html", users=users)


@admin_bp.route("/admin/user/<int:user_id>")
def view_user(user_id):
    user = User.query.get_or_404(user_id)
    return render_template("users.html", users=[user])


@admin_bp.route('/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        flash("User deleted successfully.", "success")

   
    return redirect(url_for('admin.list_users'))

@admin_bp.route('/summary')
@login_required
def admin_summary():
    total_subjects = Subject.query.count()
    total_quizzes = Quiz.query.count()
    total_users = User.query.count()

    subjects = []
    attempts = []
    top_scores = []

    all_subjects = Subject.query.all()
    for subject in all_subjects:
        subject_name = subject.name
        
        # Joined Quiz -> Chapter -> Subject
        total_attempts = (
            db.session.query(func.count(Score.score_id))
            .join(Quiz, Quiz.quiz_id == Score.quiz_id)
            .join(Chapter, Chapter.chapter_id == Quiz.chapter_id) 
            .filter(Chapter.subject_id == subject.subject_id)  
            .scalar()
        ) or 0  

        highest_score = (
            db.session.query(func.max(Score.total_score))
            .join(Quiz, Quiz.quiz_id == Score.quiz_id)
            .join(Chapter, Chapter.chapter_id == Quiz.chapter_id)  
            .filter(Chapter.subject_id == subject.subject_id)  
            .scalar()
        ) or 0  

        subjects.append(subject_name)
        attempts.append(total_attempts)
        top_scores.append(highest_score)

    return render_template('admin_summary.html', 
                           total_subjects=total_subjects,
                           total_quizzes=total_quizzes,
                           total_users=total_users,
                           subjects=subjects, 
                           attempts=attempts, 
                           top_scores=top_scores)

@admin_bp.route("/admin/search", methods=["GET"])
def admin_search():
    query = request.args.get("query", "").strip()
    results = []

    if query:
        subjects = Subject.query.filter(Subject.name.ilike(f"%{query}%")).all()
        quizzes = Quiz.query.filter(Quiz.name.ilike(f"%{query}%")).all()
        users = User.query.filter(User.username.ilike(f"%{query}%")).all()

        # Add URLs dynamically
        results = (
            [
                {
                    "name": s.name,
                    "description": s.description,
                    "url": url_for("admin.view_chapters", subject_id=s.subject_id),
                    "type": "Subject",
                }
                for s in subjects
            ]
            + [
                {
                    "name": q.name,
                    "description": q.remarks,
                    "url": url_for("admin.view_quizzes", chapter_id=q.chapter_id),
                    "type": "Quiz",
                }
                for q in quizzes
            ]
            + [
                {
                    "name": u.username,
                    "description": f"Full Name: {u.full_name}",
                    "url": url_for("admin.view_user", user_id=u.user_id),
                    "type": "User",
                }
                for u in users
            ]
        )

    return render_template("admin_search.html", query=query, results=results)

