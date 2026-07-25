from flask import Flask, render_template, session, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, CHAR, Column

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

app = Flask(__name__, template_folder='tempfol', static_folder='static', static_url_path='/')
app.secret_key = 'super secret key'

app.config['SQLALCHEMY DATABASE URI'] = 'mysql+pymysql://flaskuser:flaskuserpass@127.0.0.1:3307/flaskdb'
db.init_app(app)

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)

SQLAlchemy.create_all()


class AnonymousUser:
    def __init__(self):
        self.is_authenticated = False
        self.username = ""
        self.email = ""

users = [
    {'id': 1, "username": "frank", "email": "frank@gmail.com", "password":  "frank"},
    {"id": 2, "username": "armel", "email": "armel@gmail.com", "password":  "armel"},
    {"id": 3, "username": "ulrich", "email": "ulrich@gmail.com", "password":  "ulrich"},
    {"id": 4, "username": "gaele", "email": "gaele@gmail.com", "password":  "gaele"},
    {"id": 5, "username": "raissa", "email": "raissa@gmail.com", "password":  "raissa"},
]

def get_user_by_id(id):
    for u in users:
        if u["id"] == id:
            return u
    return AnonymousUser()

@app.route('/')
def index():
    # if session do not have a user set the session user to the default one
    if 'user_id' not in session:
        return render_template('login.html')

    user = get_user_by_id(session["user_id"])
    if not user.is_authenticated:
        return render_template('login.html')
    
    return render_template('index.html', user=user)

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        if 'username' in request.form and 'email' in request.form and 'password' in request.form:
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            for user in users:
                if username == user['username'] and email == user['email'] and password == user['password']:
                    session['user_id'] = user["id"]
                    flash("Connexion success", "success")
                    return redirect(url_for('index'))
                
            flash("Wrong Credentials", "info")

    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/logout', methods=['POST', 'GET'])
def logout():
    if request.method == "POST":
        session.pop('user_id', None)
        return redirect(url_for('login'))
    return render_template('logout.html')


if __name__ ==  '__main__':
    app.run(debug=True)