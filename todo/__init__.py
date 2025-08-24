from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy

# create an extension
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)

    # project configuration
    app.config.from_mapping(
        # DEBUG = True,
        SECRET_KEY = 'devtodo',
        SQLALCHEMY_DATABASE_URI = 'sqlite:///todolist.db',
    )

    # initialize the app with the extension
    db.init_app(app)
    
    # Register Blueprints
    from . import auth
    app.register_blueprint(auth.bp)
    
    from . import todo
    app.register_blueprint(todo.bp)

    @app.route('/')
    def index():
        return render_template('index.html')
    
    # create the models if they need to be migrated
    with app.app_context():
        db.create_all()
        
    return app