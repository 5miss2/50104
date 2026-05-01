from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录以访问此页面。'

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    login_manager.init_app(app)
    
    from app.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from app.customers import customers as customers_blueprint
    app.register_blueprint(customers_blueprint, url_prefix='/customers')
    
    from app.applications import applications as applications_blueprint
    app.register_blueprint(applications_blueprint, url_prefix='/applications')
    
    from app.materials import materials as materials_blueprint
    app.register_blueprint(materials_blueprint, url_prefix='/materials')
    
    from app.statistics import statistics as statistics_blueprint
    app.register_blueprint(statistics_blueprint, url_prefix='/statistics')
    
    with app.app_context():
        db.create_all()
    
    return app
