from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = '123'  # Needed for session management

# Initialize DB
def init_db():
    if os.path.exists('database.db'):
        os.remove('database.db')  # Delete old DB to apply structure freshly

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT NOT NULL UNIQUE,
            DBMS INTEGER,
            JAVA INTEGER,
            PYTHON INTEGER
        )
    ''')
    conn.commit()
    conn.close()

# Insert your custom students
def insert_sample_students():
    students = [
        ('Sai Sujith', '23D01A6601', 90, 92, 85),
        ('Hannan', '23D01A6602', 88, 91, 84),
        ('Soujanya', '23D01A6603', 86, 89, 90),
        ('Hima Bindhu', '23D01A6611', 87, 85, 83),
        ('Meera', '23D01A6650', 72, 80, 89),
    ]
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    for student in students:
        try:
            cursor.execute(
                "INSERT INTO students (name, roll_number, DBMS, JAVA, PYTHON) VALUES (?, ?, ?, ?, ?)",
                student
            )
        except sqlite3.IntegrityError:
            continue
    conn.commit()
    conn.close()

# Call both on start
init_db()
insert_sample_students()

@app.route('/')
def home():
    return '''
    <h2>Welcome to Online Report Card</h2>
    <p><a href="/admin">Admin Login</a></p>
    <p><a href="/student">Student Login</a></p>
    '''

@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'Admin' and password == 'hello123':
            session['admin'] = True
            return redirect('/add_marks')
        else:
            return "Invalid admin credentials"
    return render_template('login_admin.html')

@app.route('/add_marks', methods=['GET', 'POST'])
def add_marks():
    if not session.get('admin'):
        return redirect('/admin')
    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        s1 = request.form['DBMS']
        s2 = request.form['JAVA']
        s3 = request.form['PYTHON']
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO students (name, roll_number, DBMS, JAVA, PYTHON) VALUES (?, ?, ?, ?, ?)",
                           (name, roll, s1, s2, s3))
            conn.commit()
        except sqlite3.IntegrityError:
            return "Roll number already exists"
        finally:
            conn.close()
        return "Marks added successfully"
    return render_template('add_marks.html')

@app.route('/student', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        roll = request.form['roll']
        conn = sqlite3.connect('database.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE roll_number=?", (roll,))
        student = cursor.fetchone()
        conn.close()
        if student:
            return render_template('view_report.html', student=student)
        else:
            return "Roll number not found"
    return render_template('login_student.html')

if __name__ == '__main__':
    app.run(debug=True)