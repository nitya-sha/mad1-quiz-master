from flask import Blueprint, render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from models import db, User, Subject, Chapter, Quiz, Question
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for('auth.login'))  
    return render_template('admin_dashboard.html')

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
    
    # Render a form template that can be reused for add/edit
    return render_template(
        'subject_form.html',
        form_action=url_for('admin.create_subject'),
        form_title="Create New Subject",
        submit_button_text="Create",
        subject=None,               # No subject for creation
        subjects=Subject.query.all()  # If needed, for example to show a list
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
    
    # Reuse the same form template and pass the subject to pre-populate fields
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
    if subject:
        db.session.delete(subject)
        db.session.commit()
        flash('Subject deleted successfully!', 'danger')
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
        # Debugging: Print values received
        print(f"Received: Name={name}, Description={description}, Subject ID={subject_id}")

        
        if not name or not description or not subject_id:
            flash('Please fill out all fields', 'danger')
            return redirect(url_for('admin.create_chapter'))

        # Create new chapter
        new_chapter = Chapter(name=name, description=description, subject_id=subject_id)
        db.session.add(new_chapter)
        db.session.commit()

        flash('Chapter created successfully!', 'success')
        return redirect(url_for('admin.create_chapter')) 

    subjects = Subject.query.all()  # Get all subjects from the database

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
        return redirect(url_for('admin.view_chapters', subject_id=chapter.subject_id))

    return render_template(
        'chapter_form.html',
        form_action=url_for('admin.edit_chapter', chapter_id=chapter.chapter_id),
        form_title="Edit Chapter",
        submit_button_text="Update",
        chapter=chapter,
        subjects=subjects
    )

    
@admin_bp.route('/chapter/delete/<int:chapter_id>', methods=['POST'])
@login_required
def delete_chapter(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    
    if not chapter:
        flash('Chapter not found!', 'danger')
        return redirect(url_for('admin.view_chapters'))  # Redirect to chapters list

    db.session.delete(chapter)
    db.session.commit()
    flash('Chapter deleted successfully!', 'success')
    
    return redirect(url_for('admin.view_chapters'))

@admin_bp.route('/chapter/<int:chapter_id>/quizzes', methods=['GET'])
@login_required
def view_quizzes(chapter_id):
    chapter = Chapter.query.get(chapter_id)
    if not chapter:
        flash('Chapter not found!', 'danger')
        return redirect(url_for('admin.view_chapters'))

    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    return render_template('quiz.html', chapter=chapter, quizzes=quizzes)



# CRUD for Quizzes
@admin_bp.route('/admin/quiz', methods=['GET', 'POST'])
def all_quiz():
    quizzes = Quiz.query.all()  
    return render_template('quiz.html', quizzes=quizzes, chapter=None)


@admin_bp.route('/admin/quiz/create/<int:chapter_id>', methods=['GET', 'POST'])
@login_required
def create_quiz(chapter_id):
    if not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('index'))
    
    chapter = Chapter.query.get_or_404(chapter_id)
    if request.method == 'POST':
        # Handle the form submission and save the quiz
        quiz_name = request.form.get('name')
        quiz_date = request.form.get('date')
        quiz_duration = request.form.get('duration')
        quiz_remarks = request.form.get('remarks')
        
        quiz_date_obj = datetime.strptime(quiz_date, '%Y-%m-%d').date()
        
        new_quiz = Quiz(
            name=quiz_name,
            chapter_id=chapter_id,
            date_of_quiz=quiz_date_obj,
            time_duration=quiz_duration,
            remarks=quiz_remarks
        )
        db.session.add(new_quiz)
        db.session.commit()
        flash('Quiz created successfully!', 'success')
        return redirect(url_for('admin.view_quiz', quiz_id=new_quiz.quiz_id))
    
    return render_template('quiz_form.html', form_action=url_for('admin.create_quiz', chapter_id=chapter_id), 
                           form_title="Create New Quiz", 
                           submit_button_text="Create Quiz", 
                           chapter=chapter)

@admin_bp.route('/quiz/edit/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    
    # Fetch the chapter associated with this quiz (if any)
    chapter = quiz.chapter if quiz.chapter else None

    if not current_user.is_admin:
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        quiz_name = request.form.get('name')
        quiz_date = request.form.get('date')
        quiz_duration = request.form.get('duration')
        quiz_remarks = request.form.get('remarks')

        # Convert the submitted date string to a date object
        quiz_date_obj = datetime.strptime(quiz_date, '%Y-%m-%d').date()
        
        # Update the quiz attributes
        quiz.name = quiz_name
        quiz.date_of_quiz = quiz_date_obj
        quiz.time_duration = quiz_duration
        quiz.remarks = quiz_remarks

        # Handle chapter assignment (if any)
        chapter_id = request.form.get('chapter_id')
        if chapter_id and chapter_id != "none":
            chapter = Chapter.query.get_or_404(chapter_id)
            quiz.chapter = chapter
        
        # Commit the changes
        db.session.commit()
        
        flash('Quiz updated successfully!', 'success')
        return redirect(url_for('admin.view_quiz', quiz_id=quiz.quiz_id))

    # Pass the quiz and chapter to the template
    return render_template(
        'quiz_form.html',
        form_action=url_for('admin.edit_quiz', quiz_id=quiz.quiz_id),
        form_title="Edit Quiz",
        submit_button_text="Update Quiz",
        quiz=quiz,
        chapter=chapter  # Pass the chapter (which could be None)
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
        return jsonify({"success": True, "message": "User deleted"})
    return jsonify({"success": False, "message": "User not found"})

@admin_bp.route('/admin_summary')
def admin_summary():
    subjects = Subject.query.all()
    quizzes = Quiz.query.all()

    subject_labels = [subject.name for subject in subjects]
    subject_counts = [len(subject.chapters) for subject in subjects]  # Assuming each subject has chapters

    # Adjust quiz attribute as needed (for example, if there's a title or name attribute)
    quiz_labels = [str(quiz.date_of_quiz) for quiz in quizzes]  
    quiz_counts = [1 for _ in quizzes]

    return jsonify({
        "subject_labels": subject_labels,
        "subject_counts": subject_counts,
        "quiz_labels": quiz_labels,
        "quiz_counts": quiz_counts
    })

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

