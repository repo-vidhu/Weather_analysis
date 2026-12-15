from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import sqlite3
import psycopg2
import os


app=Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")


DATABASE_URL = os.environ.get("DATABASE_URL")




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
    if 'user_id' not in session:
        return redirect(url_for('home'))
     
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
    msg=""
    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn=psycopg2.connect(DATABASE_URL,sslmode="require")

        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:

            session['user_id'] = user[0]
            session['email'] = user[2]

            dat = get_weather_data()

            return render_template(
                'dashboard.html',
                dat=dat
            )
        else:
            msg="Invalid User "      # FIX 1: was "message" (undefined on GET)

        

    return render_template('index.html',msg=msg)   # FIX 2: pass msg

@app.route('/logout')
def logout():
    session.clear()
    return render_template("index.html")


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        conn=psycopg2.connect(DATABASE_URL,sslmode="require")
        cur=conn.cursor()
        email=request.form['email']
        password=request.form['password']
        cur.execute("""INSERT INTO users (email, password) VALUES (%s, %s) RETURNING id;""", ( email, password))
        conn.commit()
        conn.close()
        return redirect(url_for('home'))
    
    
    return render_template('signup.html')



if __name__ == '__main__':

    app.run(debug=True)