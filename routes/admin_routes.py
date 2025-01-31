from flask import Blueprint, render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from models import db, User, Subject, Chapter, Quiz, Question
from forms import SubjectForm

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

@admin_bp.route('/subject/create', methods=['GET','POST'])
@login_required
def create_subject():
    form = SubjectForm()
    if form.validate_on_submit():
        name = form.name.data
        description = form.description.data
        new_subject = Subject(name=name, description=description)
        db.session.add(new_subject)
        db.session.commit()
        flash('Subject created successfully!', 'success')
        return redirect(url_for('admin.subjects'))
    return render_template('subjects.html', form=form,form_action=url_for('admin.create_subject'), form_title="Create New Subject", submit_button_text="Create",subjects=Subject.query.all())

@admin_bp.route('/subject/edit/<int:subject_id>', methods=['GET','POST'])
@login_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if request.method == 'POST':
        subject.name = request.form.get('name')
        subject.description = request.form.get('description')
        db.session.commit()
        flash('Subject updated successfully!', 'success')
        return redirect(url_for('admin.subjects'))
    return render_template('subjects.html', form_action='admin.edit_subject', form_title="Edit Subject", submit_button_text="Update", form_data=subject)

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
@admin_bp.route('/chapter/create', methods=['POST'])
@login_required
def create_chapter():
    subject_id = request.form.get('subject_id')
    name = request.form.get('name')
    description = request.form.get('description')
    if subject_id and name:
        new_chapter = Chapter(subject_id=subject_id, name=name, description=description)
        db.session.add(new_chapter)
        db.session.commit()
        flash('Chapter created successfully!', 'success')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/chapter/edit/<int:chapter_id>', methods=['POST'])
@login_required
def edit_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    if chapter:
        chapter.name = request.form.get('name')
        chapter.description = request.form.get('description')
        db.session.commit()
        flash('Chapter updated successfully!', 'success')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/chapter/delete/<int:chapter_id>', methods=['POST'])
@login_required
def delete_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    if chapter:
        db.session.delete(chapter)
        db.session.commit()
        flash('Chapter deleted successfully!', 'danger')
    return redirect(url_for('admin.admin_dashboard'))

# CRUD for Quizzes
@admin_bp.route('/quiz/create', methods=['POST'])
@login_required
def create_quiz():
    chapter_id = request.form.get('chapter_id')
    date = request.form.get('date')
    time_duration = request.form.get('time_duration')
    remarks = request.form.get('remarks')
    if chapter_id:
        new_quiz = Quiz(chapter_id=chapter_id, date=date, time_duration=time_duration, remarks=remarks)
        db.session.add(new_quiz)
        db.session.commit()
        flash('Quiz created successfully!', 'success')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/quiz/edit/<int:quiz_id>', methods=['POST'])
@login_required
def edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if not current_user.is_admin:
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for('auth.login'))

    quiz.date = request.form.get('date')
    quiz.time_duration = request.form.get('time_duration')
    quiz.remarks = request.form.get('remarks')
    
    db.session.commit()
    flash('Quiz updated successfully!', 'success')

    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/quiz/delete/<int:quiz_id>', methods=['POST'])
@login_required
def delete_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz:
        db.session.delete(quiz)
        db.session.commit()
        flash('Quiz deleted successfully!', 'danger')
    return redirect(url_for('admin.admin_dashboard'))


# CRUD for Questions
@admin_bp.route('/question/create', methods=['POST'])
@login_required
def create_question():
    quiz_id = request.form.get('quiz_id')
    question_text = request.form.get('question_text')
    option_a = request.form.get('option_a')
    option_b = request.form.get('option_b')
    option_c = request.form.get('option_c')
    option_d = request.form.get('option_d')
    correct_answer = request.form.get('correct_answer')
    if quiz_id and question_text:
        new_question = Question(quiz_id=quiz_id, question_text=question_text, 
                                option_a=option_a, option_b=option_b, 
                                option_c=option_c, option_d=option_d, 
                                correct_answer=correct_answer)
        db.session.add(new_question)
        db.session.commit()
        flash('Question created successfully!', 'success')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/question/edit/<int:question_id>', methods=['POST'])
@login_required
def edit_question(question_id):
    question = Question.query.get(question_id)
    if question:
        question.question_text = request.form.get('question_text')
        question.option_a = request.form.get('option_a')
        question.option_b = request.form.get('option_b')
        question.option_c = request.form.get('option_c')
        question.option_d = request.form.get('option_d')
        question.correct_answer = request.form.get('correct_answer')
        db.session.commit()
        flash('Question updated successfully!', 'success')
    return redirect(url_for('admin.admin_dashboard'))


@admin_bp.route('/question/delete/<int:question_id>', methods=['POST'])
@login_required
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'danger')
    
    return redirect(url_for('admin.admin_dashboard'))


# View all users
@admin_bp.route('/users')
@login_required
def view_users():
    users = User.query.all()
    return render_template('users.html', users=users)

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

    quiz_labels = [quiz.name for quiz in quizzes]
    quiz_counts = [1 for _ in quizzes]  # Count occurrences

    return jsonify({
        "subject_labels": subject_labels,
        "subject_counts": subject_counts,
        "quiz_labels": quiz_labels,
        "quiz_counts": quiz_counts
    })

@admin_bp.route('/admin/admin_search', methods=['GET', 'POST'])
def admin_search():
    query = request.args.get('query')
    if query:
        # Search for subjects containing the query in their name
        results = Subject.query.filter(Subject.name.contains(query)).all()
    else:
        results = []

    return render_template('admin_search.html', query=query, results=results)
