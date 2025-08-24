from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    g
)

from .auth import login_required, from_user
from .models import Task, User
from . import db

bp = Blueprint('todo', __name__, url_prefix='/todo')

@bp.route('/list')
@login_required
def index():
    tasks = [task for task in Task.query.all() if g.user.id == task.created_by] 
    return render_template('todo/index.html', tasks=tasks)

@bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    if request.method == 'POST':
        title = request.form.get('title')
        desc = request.form.get('desc')
        # create task
        todo = Task(g.user.id, title, desc)
        db.session.add(todo)
        db.session.commit()
        return redirect(url_for('todo.index'))
    return render_template('todo/create.html')

# task is obtained with respect to its primary key
def get_task(id):
    return Task.query.get_or_404(id)

# edit tasks
@bp.route('/update/<int:id>', methods=['GET', 'POST'])
@login_required
@from_user
def update(id):
    task = get_task(id)
    if request.method == 'POST':
        task.title = request.form['title']
        task.desc = request.form['desc']
        task.state = True if request.form.get('state') == 'on' else False
        
        db.session.commit()
        return redirect(url_for('todo.index'))
    return render_template('todo/update.html', task=task)

# delete tasks
@bp.route('/delete/<int:id>')
@login_required
@from_user
def delete(id):
    task = get_task(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('todo.index'))