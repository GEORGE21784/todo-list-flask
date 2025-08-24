from flask import (
    Blueprint,
    render_template,
    request,
    url_for,
    redirect,
    flash,
    session,
    g
)

from werkzeug.security import generate_password_hash, check_password_hash
from .models import User, Task
from . import db

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user_name = User.query.filter_by(username=username).first()
        
        if user_name is None:
            user = User(username, generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            return redirect(url_for('auth.login'))
        
        flash('El usuario ya existe')
        
    return render_template('auth/register.html')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session.clear()
            session['user_id'] = user.id
            return redirect(url_for('todo.index'))
        
        flash('El nombre de usuario y/o contraseña son incorrectos')
        
    return render_template('auth/login.html')

# stay logged in to the app
@bp.before_app_request
def load_logged_app_request():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get_or_404(user_id)
        
@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# decorators
# stay logged 
from functools import wraps
def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('index'))
        return view(**kwargs)
    return wrapped_view

# you can only delete and edit tasks belonging to the user himself.
def from_user(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        task = Task.query.get_or_404(kwargs['id'])
        if task.created_by == g.user.id:
            return view(**kwargs)
        return redirect(url_for('todo.index'))
    return wrapped_view
        