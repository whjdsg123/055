from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    app.config.from_object('app.config.Config')
    
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    from app.api.circuit import circuit_bp
    from app.api.experiments import experiments_bp
    from app.api.reports import reports_bp
    from app.api.teacher import teacher_bp
    
    app.register_blueprint(circuit_bp, url_prefix='/api/circuit')
    app.register_blueprint(experiments_bp, url_prefix='/api/experiments')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(teacher_bp, url_prefix='/api/teacher')
    
    @app.route('/')
    def index():
        return {'message': '虚拟仿真实验平台 API 服务运行中', 'status': 'ok'}
    
    return app
