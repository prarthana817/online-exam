from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'super_secret_key'
# --- Database Connection ---
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="online_exam_db"
)
cursor = db.cursor(dictionary=True)

# ---------------- HOME PAGE ----------------
@app.route('/')
def index():
    return render_template('index.html')


# ---------------- AUTH ----------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        cursor.execute("INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
                       (name, email, password, role))
        db.commit()
        flash('Registration Successful! Please Login.')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            session['role'] = user['role']
            flash('Login Successful!')

            if user['role'] == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid Credentials!')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.')
    return redirect(url_for('index'))


# ---------------- TEACHER SECTION ----------------

@app.route('/teacher_dashboard')
def teacher_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'teacher':
        flash("Unauthorized Access!")
        return redirect(url_for('index'))

    cursor.execute("SELECT * FROM questions")
    questions = cursor.fetchall()
    return render_template('teacher_dashboard.html', questions=questions)


@app.route('/add_question', methods=['GET', 'POST'])
def add_question():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'teacher':
        flash("Unauthorized Access!")
        return redirect(url_for('index'))

    if request.method == 'POST':
        question_text = request.form['question_text']
        option_a = request.form['option_a']
        option_b = request.form['option_b']
        option_c = request.form['option_c']
        option_d = request.form['option_d']
        correct_option = request.form['correct_option']

        cursor.execute("""
            INSERT INTO questions (question_text, option_a, option_b, option_c, option_d, correct_option)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (question_text, option_a, option_b, option_c, option_d, correct_option))
        db.commit()
        flash("Question Added Successfully!")
        return redirect(url_for('teacher_dashboard'))
    return render_template('add_question.html')
# ---------------- VIEW QUESTIONS (Teacher) ----------------
@app.route('/view')
def view_questions():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'teacher':
        flash("Unauthorized Access!")
        return redirect(url_for('index'))

    cursor.execute("SELECT * FROM questions")
    questions = cursor.fetchall()
    return render_template('view.html', questions=questions)



# ---------------- STUDENT SECTION ----------------

@app.route('/student_dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'student':
        flash("Unauthorized Access!")
        return redirect(url_for('viewdata'))

    return render_template('student_dashboard.html')


@app.route('/exam')
def exam():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'student':
        flash("Unauthorized Access!")
        return redirect(url_for('viewdata'))

    cursor.execute("SELECT * FROM questions ORDER BY RAND() LIMIT 5")
    questions = cursor.fetchall()
    return render_template('exam.html', questions=questions)
@app.route('/submit_exam', methods=['POST'])
def submit_exam():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'student':
        flash("Unauthorized Access!")
        return redirect(url_for('viewdata'))
    
    
    score = 0
    total = 0

    for key, value in request.form.items():
        if key.startswith('q_'):
            total += 1
            qid = key.split('_')[1]
            cursor.execute("SELECT correct_option FROM questions WHERE question_id=%s", (qid,))
            correct = cursor.fetchone()['correct_option']
            if value == correct:
                score += 1

    cursor.execute(
        "INSERT INTO results (student_id, score, total) VALUES (%s, %s, %s)",
        (session['user_id'], score, total)
    )
    db.commit()

    return render_template('result.html', score=score, total=total) 

    
    # ---------------- VIEW RESULT HISTORY (Student) ----------------

    
    
@app.route('/viewdata')
def viewdata():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'student':
        flash("Unauthorized Access!")
        return redirect(url_for('index'))

    cursor.execute("""
        SELECT r.result_id, r.score, r.total, r.timestamp
        FROM results r
        WHERE r.student_id=%s
        ORDER BY r.result_id DESC
    """, (session['user_id'],))
    results = cursor.fetchall()
    return render_template('viewdata.html', results=results)
  # ---------------- STATIC PAGES ----------------

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/home')
def home():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True,port=5070)

