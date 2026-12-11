from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3


app=Flask(__name__)

def get_weather_data():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute("""
        SELECT *
        FROM weather
        ORDER BY date ASC
    """)

    data = [dict(row) for row in cur.fetchall()]

    conn.close()

    return data


@app.route("/weather")
def weather():
    return render_template("weather_data.html")


# API to provide weather data
@app.route("/api/weather")
def weather_api():
    data = get_weather_data()
    return jsonify(data)



@app.route('/')
def home():
    return render_template('index.html')




@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect("users.db")
        conn.row_factory = sqlite3.Row

        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:

            dat = get_weather_data()

            return render_template(
                'dashboard.html',
                dat=dat
            )

        return redirect(url_for('home'))

    return render_template('index.html')





@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        connect = sqlite3.connect("users.db")
        cursor=connect.cursor()
        email=request.form['email']
        password=request.form['password']
        cursor.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
        connect.commit()
        connect.close()
        return redirect(url_for('home'))
    
    
    return render_template('signup.html')




if __name__ == '__main__':

    app.run(debug=True)



