import os

class Config:
    # 秘钥配置 (用于Session加密等)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'xu-xinghang-team-secret-key-2026'
    
    # 数据库连接配置
    # 格式: mysql+pymysql://用户名:密码@地址:端口/数据库名
    # 请注意：如果你之前安装MySQL时密码不是 123456，请在这里修改
    #SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:duck_lite@localhost:3306/hospital_system'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:hsy000@localhost:3306/hospital_system'
    # 其他配置
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True # 设置为True，控制台会打印出每条执行的SQL语句，方便你们调试
    
    # 文件上传路径 (你的影像上传要用到)
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 限制最大上传 16MB