from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import psycopg2

app=Flask(__name__)

DATABASE_URL = "postgresql://db1_bop7_user:ifwmYSn8mRZHov2z1RMVXfetfSCCxzzH@dpg-dcduhm6k1f9s739vdu6g-a/db1_bop7"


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

            dat = get_weather_data()

            return render_template(
                'dashboard.html',
                dat=dat
            )
        else:
            message="Invalid User "

        

    return render_template('index.html',msg=message)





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




