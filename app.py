import os
import mysql.connector
from flask import Flask, request, render_template_string

app = Flask(__name__)

# Database connection
def get_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "techsync"),
        port=int(os.environ.get("DB_PORT", "3306"))
    )


# Main page
HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>TechSync - Faculty Finder</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #eef3f9;
            color: #172b4d;
        }
        .header {
            background: #102c54;
            color: white;
            padding: 24px;
            text-align: center;
        }
        .header h1 { margin: 0; }
        .container {
            max-width: 500px;
            margin: 65px auto;
            padding: 35px;
            background: white;
            border-radius: 15px;
            box-shadow: 0 5px 20px #00000012;
        }
        h2 { text-align: center; }
        label {
            display: block;
            margin-top: 20px;
            font-weight: bold;
        }
        select, button {
            width: 100%;
            padding: 14px;
            margin-top: 9px;
            border-radius: 8px;
            font-size: 16px;
        }
        select { border: 1px solid #ccd5e0; }
        button {
            background: #1769aa;
            color: white;
            border: none;
            cursor: pointer;
            margin-top: 28px;
        }
        button:hover { background: #102c54; }
        .footer {
            text-align: center;
            color: #718096;
            margin-top: 30px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>TechSync</h1>
        <p>Smart Faculty Availability Finder</p>
    </div>

    <div class="container">
        <h2>Find Available Faculty</h2>

        <form action="/available" method="POST">
            <label>Choose Day Order</label>
            <select name="day_order" required>
                <option value="">Select Day Order</option>
                {% for day in range(1, 7) %}
                <option value="{{ day }}">Day Order {{ day }}</option>
                {% endfor %}
            </select>

            <label>Choose Hour</label>
            <select name="hour" required>
                <option value="">Select Hour</option>
                {% for hour in range(1, 9) %}
                <option value="{{ hour }}">Hour {{ hour }}</option>
                {% endfor %}
            </select>

            <button type="submit">Find Available Faculty</button>
        </form>
    </div>

    <div class="footer">
        TechSync Faculty Availability System
    </div>
</body>
</html>
"""


# Available faculty page
RESULT_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Available Faculty - TechSync</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef3f9;
            margin: 0;
            color: #172b4d;
        }
        header {
            background: #102c54;
            color: white;
            padding: 25px;
            text-align: center;
        }
        .container {
            max-width: 750px;
            margin: 40px auto;
            padding: 25px;
            background: white;
            border-radius: 14px;
        }
        .faculty {
            padding: 18px;
            margin: 12px 0;
            border: 1px solid #dce5ef;
            border-radius: 9px;
        }
        .faculty h3 { margin: 0 0 8px; }
        .back {
            display: inline-block;
            margin-top: 20px;
            padding: 12px 22px;
            background: #1769aa;
            color: white;
            text-decoration: none;
            border-radius: 7px;
        }
        .empty {
            text-align: center;
            padding: 25px;
            color: #64748b;
        }
    </style>
</head>
<body>
    <header>
        <h1>TechSync</h1>
        <p>Available Faculty Details</p>
    </header>

    <div class="container">
        <h2>Day Order {{ day_order }} | Hour {{ hour }}</h2>

        {% if faculty %}
            {% for person in faculty %}
            <div class="faculty">
                <h3>{{ person.name }}</h3>
                <p>Faculty ID: {{ person.faculty_id }}</p>
                <p>Department: {{ person.department }}</p>
            </div>
            {% endfor %}
        {% else %}
            <div class="empty">
                <h3>No faculty available</h3>
                <p>No free faculty found for this time slot.</p>
            </div>
        {% endif %}

        <a href="/" class="back">Back to Home</a>
    </div>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HOME_PAGE)


@app.route("/available", methods=["POST"])
def available():
    day_order = request.form.get("day_order")
    hour = request.form.get("hour")

    if not day_order or not hour:
        return "Please select Day Order and Hour.", 400

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT f.faculty_id, f.name, f.department
            FROM faculty f
            WHERE f.status = 'Active'
            AND NOT EXISTS (
                SELECT 1
                FROM timetable t
                WHERE t.faculty_id = f.faculty_id
                AND t.day = %s
                AND t.hour = %s
            )
            ORDER BY f.name
        """

        cursor.execute(query, (day_order, hour))
        faculty = cursor.fetchall()

        return render_template_string(
            RESULT_PAGE,
            faculty=faculty,
            day_order=day_order,
            hour=hour
        )

    except Exception as error:
        return f"Database error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    app.run(debug=True)
