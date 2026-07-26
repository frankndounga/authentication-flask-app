from flask import Flask, render_template, session, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from werkzeug.security import generate_password_hash, check_password_hash
from flask_migrate import Migrate

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

app = Flask(__name__, template_folder='tempfol', static_folder='static', static_url_path='/')
app.secret_key = 'super secret key'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://flaskuser:flaskuserpass@127.0.0.1:3307/flaskdb'
db.init_app(app)

# User model
class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    username = db.Column(db.String(25))
    email = db.Column(db.String(40), nullable=False)
    password_hash =  db.Column(db.String(300), nullable=False)

    def set_hashed_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_passwd(self, password):
        return check_password_hash(self.password_hash, password)

# Utility functions
def get_user_in_db(u, password=None):
    user = User.query.filter_by(username=u.username).first()
    if user and user.email == u.email and user.check_passwd(password):
        return user
    return None

def get_user_by_id(user_id):
    user = User.query.filter_by(id=user_id).first()
    return user

@app.route('/')
def index():
    # if session do not have a user set the session user to the default one
    if 'user_id' not in session:
        return render_template('login.html')

    user = get_user_by_id(session["user_id"])
    if not user:
        return render_template('login.html')
    
    return render_template('index.html', user=user)

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        if 'username' in request.form and 'email' in request.form and 'password' in request.form:
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            request_user = User(username=username, email=email)
            user = get_user_in_db(request_user, password)
            if user:
                session['user_id'] = user.id
                flash("Connexion success", "success")
                return redirect(url_for('index'))
                
            flash("Wrong Credentials", "info")

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if 'username' in request.form and 'email' in request.form and 'password' in request.form:
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            user = User(username=username, email=email)
            user.set_hashed_password(password)
            if get_user_in_db(user):
                flash('A user with those credentials already exist! Please change.')
                return render_template('register.html')
            else:
                new_user = User(username=username, email=email)
                new_user.set_hashed_password(password)
                db.session.add(new_user)
                db.session.commit()
                session['user_id'] = new_user.id
                return redirect(url_for('index'))

    return render_template('register.html')

@app.route('/logout', methods=['POST', 'GET'])
def logout():
    if request.method == "POST":
        session.pop('user_id', None)
        return redirect(url_for('login'))
    return render_template('logout.html')


if __name__ ==  '__main__':
    with app.app_context():
        db.create_all()
    migrate = Migrate(app, db)
    app.run(debug=True)


# flask db init
# flask db migrate -m "Increase password length"
# flask db upgrade