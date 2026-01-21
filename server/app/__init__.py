from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import Config
import os

# 1. 初始化数据库插件 (尚未绑定到具体app)
db = SQLAlchemy()

def create_app():
    # 2. 创建 Flask 实例
    app = Flask(__name__)
    
    # 3. 加载配置 (从 config.py)
    app.config.from_object(Config)
    
    # 4. 绑定插件
    db.init_app(app)
    CORS(app) # 允许前端 Vue 跨域访问
    
    # 5. 自动创建上传目录 (用于你的影像存储)
    # 确保 server/uploads/images 和 server/uploads/masks 存在
    with app.app_context():
        upload_path = app.config.get('UPLOAD_FOLDER')
        if upload_path:
            os.makedirs(os.path.join(upload_path, 'images'), exist_ok=True)
            os.makedirs(os.path.join(upload_path, 'masks'), exist_ok=True)

    # 6. 注册蓝图 (Blueprints)
    # 这里把你们三个人的工作分开，避免代码冲突
    from app.blueprints.doctor import doctor_bp
    from app.blueprints.admin import admin_bp
    from app.blueprints.patient import patient_bp
    from app.blueprints.auth import auth_bp

    app.register_blueprint(doctor_bp, url_prefix='/api/doctor')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(patient_bp, url_prefix='/api/patient')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')

    # 7. 测试路由 (确保服务器活著)
    @app.route('/')
    def health_check():
        return "Hospital System Backend is Running! (Captain Xu)"

    return app