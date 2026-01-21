"""
Auth Blueprint
登录认证模块的所有API接口
包括：患者登录、医生登录、管理员登录
"""

from flask import Blueprint, jsonify, request
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.admin import Admin
import hashlib

auth_bp = Blueprint('auth', __name__)

# ============================================
# 辅助函数
# ============================================

def hash_password(password):
    """密码加密"""
    return hashlib.sha256(password.encode()).hexdigest()


# ============================================
# 1. 患者登录
# ============================================

@auth_bp.route('/login/patient', methods=['POST'])
def patient_login():
    """
    患者登录
    参数：username (手机号或身份证号), password
    """
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # 尝试用手机号或身份证号查找
        patient = Patient.query.filter(
            (Patient.phone == username) | (Patient.id_card == username)
        ).first()
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # 验证密码（支持明文和加密两种格式）
        if patient.password != hash_password(password) and patient.password != password:
            return jsonify({'error': 'Incorrect password'}), 401
        
        # 检查账号状态
        if not patient.status:
            return jsonify({'error': 'Account is suspended'}), 403
        
        return jsonify({
            'message': 'Login successful',
            'role': 'patient',
            'user_id': patient.patient_id,
            'name': patient.name,
            'phone': patient.phone
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 2. 医生登录
# ============================================

@auth_bp.route('/login/doctor', methods=['POST'])
def doctor_login():
    """
    医生登录
    参数：username (工号，即doctor_id), password
    """
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # 尝试将username转为整数（工号）
        try:
            doctor_id = int(username)
        except ValueError:
            return jsonify({'error': 'Invalid doctor ID format'}), 400
        
        doctor = Doctor.query.get(doctor_id)
        
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        # 验证密码（支持明文和加密两种格式）
        # 先尝试加密密码比对，如果失败则尝试明文比对
        if doctor.password != hash_password(password) and doctor.password != password:
            return jsonify({'error': 'Incorrect password'}), 401
        
        # 检查账号状态
        if not doctor.status:
            return jsonify({'error': 'Account is suspended'}), 403
        
        return jsonify({
            'message': 'Login successful',
            'role': 'doctor',
            'user_id': doctor.doctor_id,
            'name': doctor.name,
            'dept_id': doctor.dept_id,
            'title': doctor.title
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 3. 管理员登录
# ============================================

@auth_bp.route('/login/admin', methods=['POST'])
def admin_login():
    """
    管理员登录
    参数：username (管理员账号), password
    """
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # 使用username查找管理员
        admin = Admin.query.filter_by(username=username).first()
        
        if not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        # 验证密码（注意：数据库中可能是明文或加密，需要根据实际情况处理）
        # 先尝试加密密码比对
        if admin.password != hash_password(password) and admin.password != password:
            return jsonify({'error': 'Incorrect password'}), 401
        
        return jsonify({
            'message': 'Login successful',
            'role': 'admin',
            'user_id': admin.admin_id,
            'username': admin.username
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 4. 统一登录接口（自动识别角色）
# ============================================

@auth_bp.route('/login', methods=['POST'])
def unified_login():
    """
    统一登录接口
    参数：username, password, role (patient/doctor/admin)
    """
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        role = data.get('role', 'patient')
        
        if not username or not password:
            return jsonify({'error': 'Missing username or password'}), 400
        
        # 根据角色调用不同的登录逻辑
        if role == 'patient':
            return patient_login()
        elif role == 'doctor':
            return doctor_login()
        elif role == 'admin':
            return admin_login()
        else:
            return jsonify({'error': 'Invalid role'}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 5. 检查用户名是否存在（用于注册时验证）
# ============================================

@auth_bp.route('/check-username', methods=['POST'])
def check_username():
    """
    检查用户名是否已存在
    参数：username, type (phone/id_card)
    """
    try:
        data = request.json
        username = data.get('username')
        check_type = data.get('type', 'phone')
        
        if not username:
            return jsonify({'error': 'Missing username'}), 400
        
        if check_type == 'phone':
            exists = Patient.query.filter_by(phone=username).first() is not None
        elif check_type == 'id_card':
            exists = Patient.query.filter_by(id_card=username).first() is not None
        else:
            return jsonify({'error': 'Invalid check type'}), 400
        
        return jsonify({'exists': exists})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


