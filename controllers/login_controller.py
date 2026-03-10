#login_controller.py

from flask import Blueprint, request, render_template, redirect, url_for,session, flash
from models.user.user import User
from werkzeug.security import check_password_hash
login = Blueprint("login", __name__ , template_folder="templates")
users = {
    "user1": {"password": "1234", "role": "user"},
    "admin": {"password": "admin123", "role": "admin"}
}

@login.route('/login')
def login_form():
    return render_template("login.html")


@login.route('/home')
def home():
    role = session.get('role')
    user = session.get('user')

    if not user:
        flash("You must be logged in to access this page.", "warning")
        return redirect(url_for('login.login_form'))

    return render_template("home.html", user=user, role=role)



@login.route('/validated_user', methods=['POST'])
def validated_user():
    if request.method == 'POST':
        user = request.form['user']
        password = request.form['password']
        print(user, password)

        if user in users and users[user]['password'] == password:
            session['user'] = user
            session['role'] = users[user]['role']
            flash(f"Welcome, {user}!", "success")
            return redirect(url_for('login.home'))
        else:
            flash("Invalid credentials", "danger")
            return render_template('login.html')
    return render_template('login.html')

@login.route('/list_users')
def list_users():
    global users
    return render_template("users.html", devices=users)

@login.route('/register_user')
def register_user():
    return render_template("register_user.html")

@login.route('/add_user', methods=['GET','POST'])
def add_user():
    global users
    if request.method == 'POST':
        user = request.form['user']
        password = request.form['password']
    else:
        user = request.args.get('user', None)
        password = request.args.get('password', None)
    users[user] = password
    return render_template("users.html", devices=users)
@login.route('/remove_user')
def remove_user():
    return render_template("remove_user.html",devices=users)
@login.route('/del_user', methods=['GET','POST'])
def del_user():
    global users
    if request.method == 'POST':
        print(request.form)
        user = request.form['user']
    else:
        user = request.args.get('user', None)
        users.pop(user)
    return render_template("users.html",
    devices=users)