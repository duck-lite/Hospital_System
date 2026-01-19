from flask import Blueprint, jsonify
from app import db
from sqlalchemy import text

# 定义蓝图
doctor_bp = Blueprint('doctor', __name__)

# 测试接口：http://127.0.0.1:5000/api/doctor/test
@doctor_bp.route('/test', methods=['GET'])
def test_doctor():
    try:
        # 测试数据库连接
        db.session.execute(text('SELECT 1'))
        return jsonify({
            "message": "医生工作站服务正常",
            "db_status": "Database Connected Successfully",
            "leader": "徐星航"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500