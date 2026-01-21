"""
Patient Blueprint
患者模块的所有API接口
包括：患者注册、查看排班、挂号、查看病历、个人信息管理
"""

from flask import Blueprint, jsonify, request
from app import db
from app.models.patient import Patient, MedicalRecord, Registration
from app.models.doctor import Doctor, Department, Schedule
from app.models.admin import WaitingRoom
from sqlalchemy import func, and_
from datetime import datetime, date
import hashlib

patient_bp = Blueprint('patient', __name__)

# ============================================
# 辅助函数
# ============================================

def hash_password(password):
    """密码加密"""
    return hashlib.sha256(password.encode()).hexdigest()

def calculate_age(birth_date):
    """计算年龄"""
    if not birth_date:
        return 0
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

# ============================================
# 1. 患者注册
# ============================================

@patient_bp.route('/register', methods=['POST'])
def register():
    """
    患者注册
    参数：name, gender, id_card, phone, password, birth_date
    """
    try:
        data = request.json
        
        # 验证必填字段
        required_fields = ['name', 'gender', 'id_card', 'phone', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # 验证密码长度
        if len(data['password']) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400
        
        # 检查身份证号是否已存在
        existing_patient = Patient.query.filter_by(id_card=data['id_card']).first()
        if existing_patient:
            return jsonify({'error': 'ID card already registered'}), 409
        
        # 检查手机号是否已存在
        existing_phone = Patient.query.filter_by(phone=data['phone']).first()
        if existing_phone:
            return jsonify({'error': 'Phone number already registered'}), 409
        
        # 创建新患者
        new_patient = Patient(
            name=data['name'],
            gender=data['gender'],
            id_card=data['id_card'],
            phone=data['phone'],
            password=hash_password(data['password']),
            birth_date=datetime.strptime(data['birth_date'], '%Y-%m-%d').date() if data.get('birth_date') else None,
            status=True
        )
        
        db.session.add(new_patient)
        db.session.commit()
        
        return jsonify({
            'message': 'Registration successful',
            'patient_id': new_patient.patient_id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# 2. 查看排班信息
# ============================================

@patient_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """
    获取可用排班列表
    参数：date (可选，默认今天), dept_id (可选)
    """
    try:
        date_str = request.args.get('date', '')
        dept_id = request.args.get('dept_id', '')
        
        if date_str:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            target_date = date.today()
        
        # 查询可用排班
        query = db.session.query(
            Schedule,
            Doctor.name.label('doctor_name'),
            Doctor.title,
            Doctor.specialty,
            Doctor.reg_fee,
            Department.dept_name
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            Department, Schedule.dept_id == Department.dept_id
        ).filter(
            Schedule.work_date == target_date,
            Schedule.status == True,
            Schedule.left_quota > 0
        )
        
        if dept_id:
            query = query.filter(Schedule.dept_id == int(dept_id))
        
        schedules = query.all()
        
        result = []
        for schedule, doctor_name, title, specialty, reg_fee, dept_name in schedules:
            result.append({
                'schedule_id': schedule.schedule_id,
                'dept_id': schedule.dept_id,
                'dept_name': dept_name,
                'doctor_id': schedule.doctor_id,
                'doctor_name': doctor_name,
                'title': title,
                'specialty': specialty,
                'reg_fee': float(reg_fee) if reg_fee else 0,
                'work_date': schedule.work_date.strftime('%Y-%m-%d'),
                'shift_type': schedule.shift_type,
                'total_quota': schedule.total_quota,
                'left_quota': schedule.left_quota
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 3. 患者挂号
# ============================================

@patient_bp.route('/register-appointment', methods=['POST'])
def register_appointment():
    """
    患者挂号
    参数：patient_id, schedule_id, waiting_room_id
    """
    try:
        data = request.json
        patient_id = data.get('patient_id')
        schedule_id = data.get('schedule_id')
        waiting_room_id = data.get('waiting_room_id')
        
        if not all([patient_id, schedule_id, waiting_room_id]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # 检查排班是否存在且有剩余号源
        schedule = Schedule.query.filter_by(schedule_id=schedule_id).with_for_update().first()
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        if schedule.left_quota <= 0:
            return jsonify({'error': 'No quota left'}), 409
        
        if not schedule.status:
            return jsonify({'error': 'Schedule is suspended'}), 409
        
        # 检查患者是否已挂该排班
        existing_reg = Registration.query.filter_by(
            patient_id=patient_id,
            schedule_id=schedule_id
        ).filter(
            Registration.status.in_(['待诊', '就诊中'])
        ).first()
        
        if existing_reg:
            return jsonify({'error': 'Already registered for this schedule'}), 409
        
        # 生成排队号码
        today_str = datetime.now().strftime('%Y-%m-%d')
        last_reg = Registration.query.filter(
            Registration.waiting_room_id == waiting_room_id,
            func.date(Registration.reg_time) == datetime.strptime(today_str, '%Y-%m-%d').date()
        ).order_by(Registration.queue_number.desc()).first()
        
        if last_reg and last_reg.queue_number:
            try:
                num = int(last_reg.queue_number[1:]) + 1
            except:
                num = 1
        else:
            num = 1
        
        queue_number = f"A{num:03d}"
        
        # 创建挂号记录
        new_reg = Registration(
            patient_id=patient_id,
            schedule_id=schedule_id,
            waiting_room_id=waiting_room_id,
            queue_number=queue_number,
            status='待诊'
        )
        
        # 扣减号源
        schedule.left_quota -= 1
        
        db.session.add(new_reg)
        db.session.commit()
        
        return jsonify({
            'message': 'Registration successful',
            'reg_id': new_reg.reg_id,
            'queue_number': queue_number
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# 4. 查看我的挂号记录
# ============================================

@patient_bp.route('/my-registrations/<int:patient_id>', methods=['GET'])
def get_my_registrations(patient_id):
    """
    获取患者的挂号记录
    """
    try:
        registrations = db.session.query(
            Registration,
            Doctor.name.label('doctor_name'),
            Department.dept_name,
            Schedule.work_date,
            Schedule.shift_type,
            WaitingRoom.room_name
        ).join(
            Schedule, Registration.schedule_id == Schedule.schedule_id
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            Department, Schedule.dept_id == Department.dept_id
        ).join(
            WaitingRoom, Registration.waiting_room_id == WaitingRoom.waiting_room_id
        ).filter(
            Registration.patient_id == patient_id
        ).order_by(
            Registration.reg_time.desc()
        ).all()
        
        result = []
        for reg, doctor_name, dept_name, work_date, shift_type, room_name in registrations:
            result.append({
                'reg_id': reg.reg_id,
                'queue_number': reg.queue_number,
                'doctor_name': doctor_name,
                'dept_name': dept_name,
                'work_date': work_date.strftime('%Y-%m-%d'),
                'shift_type': shift_type,
                'room_name': room_name,
                'reg_time': reg.reg_time.strftime('%Y-%m-%d %H:%M:%S') if reg.reg_time else '',
                'status': reg.status
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 5. 查看我的病历
# ============================================

@patient_bp.route('/my-records/<int:patient_id>', methods=['GET'])
def get_my_records(patient_id):
    """
    获取患者的病历记录
    """
    try:
        records = db.session.query(
            MedicalRecord,
            Doctor.name.label('doctor_name'),
            Department.dept_name
        ).outerjoin(
            Doctor, MedicalRecord.doctor_id == Doctor.doctor_id
        ).outerjoin(
            Department, Doctor.dept_id == Department.dept_id
        ).filter(
            MedicalRecord.patient_id == patient_id
        ).order_by(
            MedicalRecord.create_time.desc()
        ).all()
        
        result = []
        for record, doctor_name, dept_name in records:
            result.append({
                'record_id': record.record_id,
                'doctor_name': doctor_name or '未知',
                'dept_name': dept_name or '未知',
                'chief_complaint': record.chief_complaint,
                'present_illness': record.present_illness,
                'diagnosis': record.diagnosis,
                'prescription': record.prescription,
                'create_time': record.create_time.strftime('%Y-%m-%d %H:%M:%S') if record.create_time else ''
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 6. 获取患者个人信息
# ============================================

@patient_bp.route('/profile/<int:patient_id>', methods=['GET'])
def get_profile(patient_id):
    """
    获取患者个人信息
    """
    try:
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        return jsonify({
            'patient_id': patient.patient_id,
            'name': patient.name,
            'gender': patient.gender,
            'id_card': patient.id_card,
            'phone': patient.phone,
            'birth_date': patient.birth_date.strftime('%Y-%m-%d') if patient.birth_date else '',
            'age': calculate_age(patient.birth_date),
            'reg_time': patient.reg_time.strftime('%Y-%m-%d %H:%M:%S') if patient.reg_time else '',
            'status': patient.status
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 7. 修改患者个人信息
# ============================================

@patient_bp.route('/profile/<int:patient_id>', methods=['PUT'])
def update_profile(patient_id):
    """
    修改患者个人信息
    参数：name, phone, birth_date
    """
    try:
        data = request.json
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # 更新允许修改的字段
        if 'name' in data:
            patient.name = data['name']
        
        if 'phone' in data:
            # 检查手机号是否被其他人使用
            existing = Patient.query.filter(
                Patient.phone == data['phone'],
                Patient.patient_id != patient_id
            ).first()
            if existing:
                return jsonify({'error': 'Phone number already in use'}), 409
            patient.phone = data['phone']
        
        if 'birth_date' in data:
            patient.birth_date = datetime.strptime(data['birth_date'], '%Y-%m-%d').date()
        
        db.session.commit()
        
        return jsonify({'message': 'Profile updated successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# 8. 修改密码
# ============================================

@patient_bp.route('/change-password/<int:patient_id>', methods=['POST'])
def change_password(patient_id):
    """
    修改密码
    参数：old_password, new_password
    """
    try:
        data = request.json
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        
        if not old_password or not new_password:
            return jsonify({'error': 'Missing required fields'}), 400
        
        if len(new_password) < 6:
            return jsonify({'error': 'New password must be at least 6 characters'}), 400
        
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # 验证旧密码
        if patient.password != hash_password(old_password):
            return jsonify({'error': 'Old password is incorrect'}), 401
        
        # 更新密码
        patient.password = hash_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# 9. 获取科室列表
# ============================================

@patient_bp.route('/departments', methods=['GET'])
def get_departments():
    """
    获取所有科室列表
    """
    try:
        departments = Department.query.all()
        
        result = []
        for dept in departments:
            # 统计今日该科室的可用号源
            today = date.today()
            available_quota = db.session.query(
                func.sum(Schedule.left_quota)
            ).filter(
                Schedule.dept_id == dept.dept_id,
                Schedule.work_date == today,
                Schedule.status == True
            ).scalar() or 0
            
            # 统计今日该科室的候诊人数
            waiting_count = db.session.query(
                func.count(Registration.reg_id)
            ).join(
                Schedule, Registration.schedule_id == Schedule.schedule_id
            ).filter(
                Schedule.dept_id == dept.dept_id,
                func.date(Registration.reg_time) == today,
                Registration.status.in_(['待诊', '就诊中'])
            ).scalar() or 0
            
            result.append({
                'dept_id': dept.dept_id,
                'dept_name': dept.dept_name,
                'description': dept.description,
                'available': int(available_quota),
                'waiting': int(waiting_count)
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 10. 获取候诊室列表
# ============================================

@patient_bp.route('/waiting-rooms', methods=['GET'])
def get_waiting_rooms():
    """
    获取候诊室列表
    """
    try:
        rooms = WaitingRoom.query.all()
        
        result = [{
            'waiting_room_id': r.waiting_room_id,
            'room_name': r.room_name,
            'location': r.location,
            'max_capacity': r.max_capacity
        } for r in rooms]
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/waiting-room/<int:waiting_room_id>/current-calling', methods=['GET'])
def get_current_calling(waiting_room_id):
    """
    获取指定候诊室的当前叫号信息
    返回：当前正在呼叫的号码、候诊人数等
    """
    try:
        # 查询该候诊室中状态为"就诊中"且call_status为"正在呼叫"的最新记录
        from app.models.admin import TriageRecord
        
        current_calling = db.session.query(
            Registration.queue_number,
            TriageRecord.triage_time
        ).join(
            TriageRecord,
            and_(
                Registration.patient_id == TriageRecord.patient_id,
                Registration.waiting_room_id == TriageRecord.waiting_room_id
            )
        ).filter(
            Registration.waiting_room_id == waiting_room_id,
            Registration.status == '就诊中',
            TriageRecord.call_status == '正在呼叫'
        ).order_by(
            TriageRecord.triage_time.desc()
        ).first()
        
        # 统计该候诊室的候诊人数（待诊 + 就诊中）
        waiting_count = Registration.query.filter(
            Registration.waiting_room_id == waiting_room_id,
            Registration.status.in_(['待诊', '就诊中'])
        ).count()
        
        result = {
            'current_calling': current_calling[0] if current_calling else None,
            'waiting_count': waiting_count
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



