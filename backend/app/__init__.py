from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    app.config.from_object('app.config.Config')
    
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    jwt = JWTManager(app)
    
    from app.api.circuit import circuit_bp
    from app.api.experiments import experiments_bp
    from app.api.reports import reports_bp
    from app.api.teacher import teacher_bp
    from app.api.auth import auth_bp
    
    app.register_blueprint(circuit_bp, url_prefix='/api/circuit')
    app.register_blueprint(experiments_bp, url_prefix='/api/experiments')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(teacher_bp, url_prefix='/api/teacher')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return {'success': False, 'message': 'Token已过期'}, 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return {'success': False, 'message': '无效的Token'}, 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return {'success': False, 'message': '缺少认证Token'}, 401
    
    @app.route('/')
    def index():
        return {'message': '虚拟仿真实验平台 API 服务运行中', 'status': 'ok'}
    
    return app
