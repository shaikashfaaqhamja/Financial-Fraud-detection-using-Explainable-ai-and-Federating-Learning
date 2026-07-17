from flask import Flask, url_for, redirect, render_template, request, session
import mysql.connector, os, re
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from werkzeug.security import generate_password_hash, check_password_hash
import joblib

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

mydb = mysql.connector.connect(
    host=os.environ.get("DB_HOST", "localhost"),
    user=os.environ.get("DB_USER", "root"),
    password=os.environ.get("DB_PASSWORD", ""),
    port=os.environ.get("DB_PORT", "3306"),
    database=os.environ.get("DB_NAME", "transaction_db")
)

mycursor = mydb.cursor()

def executionquery(query,values):
    mycursor.execute(query,values)
    mydb.commit()
    return

def retrivequery1(query,values):
    mycursor.execute(query,values)
    data = mycursor.fetchall()
    return data

def retrivequery2(query):
    mycursor.execute(query)
    data = mycursor.fetchall()
    return data

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        c_password = request.form['c_password']
        if password == c_password:
            query = "SELECT UPPER(email) FROM users"
            email_data = retrivequery2(query)
            email_data_list = []
            for i in email_data:
                email_data_list.append(i[0])
            if email.upper() not in email_data_list:
                password_hash = generate_password_hash(password)
                query = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
                values = (name, email, password_hash)
                executionquery(query, values)
                return render_template('login.html', message="Successfully Registered!")
            return render_template('register.html', message="This email ID is already exists!")
        return render_template('register.html', message="Conform password is not match!")
    return render_template('register.html')


@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        query = "SELECT name, password FROM users WHERE UPPER(email) = %s"
        values = (email.upper(),)
        user_data = retrivequery1(query, values)

        if user_data:
            name, password_hash = user_data[0]
            if check_password_hash(password_hash, password):
                session['email'] = email
                session['name'] = name
                return render_template('home.html', message=f"Welcome to Home page {name}")
            return render_template('login.html', message="Invalid Password!!")
        return render_template('login.html', message="This email ID does not exist!")
    return render_template('login.html')


@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')
@app.route('/upload',methods = ["GET","POST"])
def upload():
    if request.method == "POST":
        file = request.files['file']
        df = pd.read_csv(file)
        df = df.head(500)
        df = df.to_html()
        return render_template('upload.html', df = df)
    return render_template('upload.html')


@app.route('/prediction', methods=["GET", "POST"])
def prediction():
    result = None
    if request.method == "POST":
             
        type = int(request.form['type'])
        amount = float(request.form['amount'])
        oldbalanceOrg = float(request.form['oldbalanceOrg'])
        newbalanceOrig = float(request.form['newbalanceOrig'])
        oldbalanceDest = float(request.form['oldbalanceDest'])
        newbalanceDest = float(request.form['newbalanceDest'])
        
        # Load the saved models
        model = joblib.load('random_forest_model.joblib')

        def prediction_function(inputs):
            classes = {0 : "No Fraud Transaction", 1 : "Fraud Transaction"}
            prediction = model.predict(inputs)
            result = classes[prediction[0]]
            return result

        inputs =[[type, amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest]]

        result = prediction_function(inputs)

    return render_template('prediction.html', prediction = result)




if __name__ == '__main__':
    app.run(debug = True)