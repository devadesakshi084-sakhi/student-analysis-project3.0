from flask import Flask, render_template, request
import sqlite3
import numpy as np
import os
import matplotlib.pyplot as plt
import pandas as pd

app = Flask(__name__)

grade_points = {
    "O": 10,
    "A+": 9,
    "A": 8,
    "B+": 7,
    "B": 6,
    "C": 5,
    "P": 4,
    "F": 0
}

# Ensure database folder exists
if not os.path.exists("database"):
    os.makedirs("database")

def init_db():
    conn = sqlite3.connect("database/students.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            roll TEXT,
            cs INTEGER,
            sub1 TEXT,
            sub1_grade INTEGER,
            sub2 TEXT,
            sub2_grade INTEGER,
            average REAL
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/form')
def form():
    return render_template("form.html")

@app.route('/result', methods=['POST'])
def result():
    name = request.form['name']
    roll = request.form['roll']
    cs = grade_points[request.form['cs']]
    sub1 = request.form['sub1']
    sub2 = request.form['sub2']
    sub1_grade = grade_points[request.form['sub1_grade']]
    sub2_grade = grade_points[request.form['sub2_grade']]

    grades = [cs, sub1_grade, sub2_grade]
    average = np.mean(grades)

    # Performance category
    if average >= 8.5:
        performance = "Excellent"
        suggestion = "Maintain consistency. Prepare for competitive exams or higher studies."
    elif average >= 7:
        performance = "Good"
        suggestion = "Improve weak subject areas and practice regularly."
    elif average >= 5:
        performance = "Average"
        suggestion = "Create a study schedule and revise fundamentals."
    else:
        performance = "Needs Improvement"
        suggestion = "Meet academic mentor and focus on core concepts."

    # Save to DB
    conn = sqlite3.connect("database/students.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO students (name, roll, cs, sub1, sub1_grade, sub2, sub2_grade, average)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, roll, cs, sub1, sub1_grade, sub2, sub2_grade, average))
    conn.commit()
    conn.close()

    # Generate graph
    subjects = ["Computer Science", sub1, sub2]
    values = grades

    plt.figure()
    plt.bar(subjects, values)
    plt.xlabel("Subjects")
    plt.ylabel("Grade Points")
    plt.title("Performance Analysis")
    plt.ylim(0, 10)
    plt.savefig("static/chart.png")
    plt.close()

    return render_template("result.html",
                           name=name,
                           average=round(average,2),
                           performance=performance,
                           suggestion=suggestion)

#import_google_form_data()

if __name__ == "__main__":
    app.run(debug=True)

def import_google_form_data():
    print("Reading CSV file...")

    df = pd.read_csv("data/form_data.csv")

    conn = sqlite3.connect("database/students.db")
    cursor = conn.cursor()

    for index, row in df.iterrows():

        name = row['Full Name']
        roll = row['Roll Number']
        cs = grade_points[row['Computer Science Grade']]
        sub1 = row['Subject 1']
        sub1_grade = grade_points[row['Subject 1 Grade']]
        sub2 = row['Subject 2']
        sub2_grade = grade_points[row['Subject 2 Grade']]

        average = np.mean([cs, sub1_grade, sub2_grade])

        cursor.execute("""
            INSERT INTO students
            (name, roll, cs, sub1, sub1_grade, sub2, sub2_grade, average)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, roll, cs, sub1, sub1_grade, sub2, sub2_grade, average))

    conn.commit()
    conn.close()

    print("Google Form Data Imported Successfully!")    

    