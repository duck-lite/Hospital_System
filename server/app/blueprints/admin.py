"""
Admin Blueprint
管理员模块的所有API接口
包括：数据总览、挂号管理、候诊与分诊管理、排班管理
"""

from flask import Blueprint, jsonify, request
from app import db
from app.models.admin import (
    Patient, MedicalRecord, WaitingRoom, Registration, TriageRecord,
    Doctor, Department, ConsultationRoom, Schedule, MedicalImaging
)
from sqlalchemy import func, and_, or_
from datetime import datetime, date, timedelta
import string

admin_bp = Blueprint('admin', __name__)

# ============================================
# 辅助函数
# ============================================

def generate_queue_number(waiting_room_id, date_str):
    """
    生成排队号码 (如 A001, A002...)
    规则：每个候诊室每天从 A001 开始编号
    """
    # 获取今天该候诊室已有的最大编号
    today_start = datetime.strptime(date_str, '%Y-%m-%d')
    today_end = today_start + timedelta(days=1)
    
    last_reg = Registration.query.filter(
        Registration.waiting_room_id == waiting_room_id,
        Registration.reg_time >= today_start,
        Registration.reg_time < today_end
    ).order_by(Registration.queue_number.desc()).first()
    
    if last_reg and last_reg.queue_number:
        # 提取数字部分并加1
        try:
            num = int(last_reg.queue_number[1:]) + 1
        except:
            num = 1
    else:
        num = 1
    
    return f"A{num:03d}"  # A001, A002...


# ============================================
# 1. Dashboard API - 数据总览
# ============================================

@admin_bp.route('/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """
    获取仪表盘统计数据
    返回：今日挂号数、候诊人数、已完成数、在岗医生数
    """
    try:
        today = date.today()
        
        # 今日挂号数
        today_registrations = Registration.query.filter(
            func.date(Registration.reg_time) == today
        ).count()
        
        # 候诊人数 (状态为 待诊 或 就诊中)
        waiting_patients = Registration.query.filter(
            Registration.status.in_(['待诊', '就诊中'])
        ).count()
        
        # 今日已完成数
        completed_today = Registration.query.filter(
            func.date(Registration.reg_time) == today,
            Registration.status == '已完成'
        ).count()
        
        # 在岗医生数 (今日有排班且状态正常的医生)
        on_duty_doctors = db.session.query(Schedule.doctor_id).filter(
            Schedule.work_date == today,
            Schedule.status == True
        ).distinct().count()
        
        return jsonify({
            'todayRegistrations': today_registrations,
            'waitingPatients': waiting_patients,
            'completedToday': completed_today,
            'onDutyDoctors': on_duty_doctors
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/dashboard/waiting-rooms', methods=['GET'])
def get_waiting_rooms_status():
    """
    获取候诊室实时状态
    返回：候诊室列表及当前人数、容量、占用率
    """
    try:
        rooms = WaitingRoom.query.all()
        result = []
        
        for room in rooms:
            # 统计当前候诊室的候诊人数 (待诊 + 就诊中)
            current_count = Registration.query.filter(
                Registration.waiting_room_id == room.waiting_room_id,
                Registration.status.in_(['待诊', '就诊中'])
            ).count()
            
            result.append({
                'waiting_room_id': room.waiting_room_id,
                'room_name': room.room_name,
                'location': room.location,
                'current_count': current_count,
                'max_capacity': room.max_capacity
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/dashboard/today-schedules', methods=['GET'])
def get_today_schedules():
    """
    获取今日排班概览
    返回：今日所有排班信息及号源使用情况
    """
    try:
        today = date.today()
        
        # 联表查询：Schedule -> Doctor -> Department -> ConsultationRoom
        schedules = db.session.query(
            Schedule,
            Doctor.name.label('doctor_name'),
            Department.dept_name,
            ConsultationRoom.room_number
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            Department, Schedule.dept_id == Department.dept_id
        ).join(
            ConsultationRoom, Schedule.room_id == ConsultationRoom.room_id
        ).filter(
            Schedule.work_date == today
        ).all()
        
        result = []
        for schedule, doctor_name, dept_name, room_number in schedules:
            result.append({
                'schedule_id': schedule.schedule_id,
                'doctor_name': doctor_name,
                'dept_name': dept_name,
                'room_number': room_number,
                'shift_type': schedule.shift_type,
                'total_quota': schedule.total_quota,
                'left_quota': schedule.left_quota,
                'status': 1 if schedule.status else 0
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 2. Registration API - 挂号管理
# ============================================

@admin_bp.route('/registrations', methods=['GET'])
def get_registrations():
    """
    获取挂号列表 (支持搜索和分页)
    参数：patientName, status, date, page, pageSize
    """
    try:
        # 获取查询参数
        patient_name = request.args.get('patientName', '')
        status = request.args.get('status', '')
        date_str = request.args.get('date', '')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 10))
        
        # 构建查询
        query = db.session.query(
            Registration,
            Patient.name.label('patient_name'),
            Patient.phone.label('patient_phone'),
            Doctor.name.label('doctor_name'),
            Department.dept_name,
            WaitingRoom.room_name.label('waiting_room_name'),
            Schedule.shift_type
        ).join(
            Patient, Registration.patient_id == Patient.patient_id
        ).join(
            Schedule, Registration.schedule_id == Schedule.schedule_id
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            Department, Schedule.dept_id == Department.dept_id
        ).join(
            WaitingRoom, Registration.waiting_room_id == WaitingRoom.waiting_room_id
        )
        
        # 应用过滤条件
        if patient_name:
            query = query.filter(Patient.name.like(f'%{patient_name}%'))
        
        if status:
            query = query.filter(Registration.status == status)
        
        if date_str:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            query = query.filter(func.date(Registration.reg_time) == target_date)
        
        # 排序：按挂号时间倒序
        query = query.order_by(Registration.reg_time.desc())
        
        # 分页
        total = query.count()
        registrations = query.offset((page - 1) * page_size).limit(page_size).all()
        
        result = []
        for reg, patient_name, patient_phone, doctor_name, dept_name, waiting_room_name, shift_type in registrations:
            result.append({
                'reg_id': reg.reg_id,
                'queue_number': reg.queue_number,
                'patient_id': reg.patient_id,
                'patient_name': patient_name,
                'patient_phone': patient_phone,
                'doctor_name': doctor_name,
                'dept_name': dept_name,
                'waiting_room_name': waiting_room_name,
                'shift_type': shift_type,
                'reg_time': reg.reg_time.strftime('%Y-%m-%d %H:%M:%S') if reg.reg_time else '',
                'status': reg.status,
                'schedule_id': reg.schedule_id,
                'waiting_room_id': reg.waiting_room_id
            })
        
        return jsonify({
            'list': result,
            'total': total,
            'page': page,
            'pageSize': page_size
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/registrations', methods=['POST'])
def create_registration():
    """
    新增挂号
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
        
        # 生成排队号码
        today_str = datetime.now().strftime('%Y-%m-%d')
        queue_number = generate_queue_number(waiting_room_id, today_str)
        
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
            'message': 'Registration created successfully',
            'reg_id': new_reg.reg_id,
            'queue_number': queue_number
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/registrations/<int:reg_id>', methods=['PUT'])
def update_registration(reg_id):
    """
    修改挂号信息
    参数：schedule_id, waiting_room_id
    """
    try:
        data = request.json
        reg = Registration.query.get(reg_id)
        
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
        
        if reg.status != '待诊':
            return jsonify({'error': 'Can only modify waiting registrations'}), 409
        
        # 如果修改了排班，需要处理号源
        new_schedule_id = data.get('schedule_id')
        if new_schedule_id and new_schedule_id != reg.schedule_id:
            # 恢复原排班号源
            old_schedule = Schedule.query.get(reg.schedule_id)
            if old_schedule:
                old_schedule.left_quota += 1
            
            # 扣减新排班号源
            new_schedule = Schedule.query.filter_by(schedule_id=new_schedule_id).with_for_update().first()
            if not new_schedule or new_schedule.left_quota <= 0:
                return jsonify({'error': 'New schedule has no quota'}), 409
            
            new_schedule.left_quota -= 1
            reg.schedule_id = new_schedule_id
        
        # 更新候诊室
        if 'waiting_room_id' in data:
            reg.waiting_room_id = data['waiting_room_id']
        
        db.session.commit()
        
        return jsonify({'message': 'Registration updated successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/registrations/<int:reg_id>/cancel', methods=['POST'])
def cancel_registration(reg_id):
    """
    退号
    """
    try:
        reg = Registration.query.get(reg_id)
        
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
        
        if reg.status != '待诊':
            return jsonify({'error': 'Can only cancel waiting registrations'}), 409
        
        # 恢复号源
        schedule = Schedule.query.get(reg.schedule_id)
        if schedule:
            schedule.left_quota += 1
        
        # 更新状态
        reg.status = '已退号'
        
        db.session.commit()
        
        return jsonify({'message': 'Registration cancelled successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# 3. 辅助数据API - 用于下拉选择
# ============================================

@admin_bp.route('/patients', methods=['GET'])
def get_patients():
    """获取患者列表"""
    try:
        patients = Patient.query.filter_by(status=True).all()
        result = [{
            'patient_id': p.patient_id,
            'name': p.name,
            'phone': p.phone,
            'gender': p.gender,
            'id_card': p.id_card
        } for p in patients]
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/schedules/available', methods=['GET'])
def get_available_schedules():
    """
    获取可用排班列表 (有剩余号源的)
    参数：date (可选，默认今天)
    """
    try:
        date_str = request.args.get('date', '')
        if date_str:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            target_date = date.today()
        
        schedules = db.session.query(
            Schedule,
            Doctor.name.label('doctor_name'),
            Department.dept_name
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            Department, Schedule.dept_id == Department.dept_id
        ).filter(
            Schedule.work_date == target_date,
            Schedule.status == True,
            Schedule.left_quota > 0
        ).all()
        
        result = []
        for schedule, doctor_name, dept_name in schedules:
            result.append({
                'schedule_id': schedule.schedule_id,
                'doctor_id': schedule.doctor_id,
                'doctor_name': doctor_name,
                'dept_name': dept_name,
                'shift_type': schedule.shift_type,
                'left_quota': schedule.left_quota,
                'work_date': schedule.work_date.strftime('%Y-%m-%d')
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/waiting-rooms', methods=['GET'])
def get_waiting_rooms():
    """获取候诊室列表"""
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


# ============================================
# 4. Waiting & Triage API - 候诊与分诊管理
# ============================================

@admin_bp.route('/waiting/queue/<int:waiting_room_id>', methods=['GET'])
def get_waiting_queue(waiting_room_id):
    """
    获取指定候诊室的候诊队列
    返回：按排队号排序的待诊患者列表
    """
    try:
        # 联表查询：Registration -> Patient -> Schedule -> Doctor -> ConsultationRoom
        queue = db.session.query(
            Registration,
            Patient.name.label('patient_name'),
            Doctor.name.label('doctor_name'),
            ConsultationRoom.room_number,
            TriageRecord.call_status
        ).join(
            Patient, Registration.patient_id == Patient.patient_id
        ).join(
            Schedule, Registration.schedule_id == Schedule.schedule_id
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            ConsultationRoom, Schedule.room_id == ConsultationRoom.room_id
        ).outerjoin(
            TriageRecord, 
            and_(
                Registration.patient_id == TriageRecord.patient_id,
                Registration.waiting_room_id == TriageRecord.waiting_room_id
            )
        ).filter(
            Registration.waiting_room_id == waiting_room_id,
            Registration.status.in_(['待诊', '就诊中'])
        ).order_by(
            Registration.queue_number.asc()
        ).all()
        
        result = []
        for reg, patient_name, doctor_name, room_number, call_status in queue:
            # 计算等待时长（分钟）
            wait_time = 0
            if reg.reg_time:
                wait_time = int((datetime.now() - reg.reg_time).total_seconds() / 60)
            
            result.append({
                'reg_id': reg.reg_id,
                'queue_number': reg.queue_number,
                'patient_id': reg.patient_id,
                'patient_name': patient_name,
                'doctor_name': doctor_name,
                'room_number': room_number,
                'reg_time': reg.reg_time.strftime('%Y-%m-%d %H:%M:%S') if reg.reg_time else '',
                'wait_time': wait_time,
                'status': reg.status,
                'call_status': call_status if call_status else '等待中'
            })
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/waiting/call', methods=['POST'])
def call_patient():
    """
    管理员呼叫患者（从候诊室呼叫进入诊室）
    参数：reg_id, room_id (诊室ID)
    流程：患者状态从"待诊"变为"就诊中"，此时医生页面才能看到该患者
    """
    try:
        data = request.json
        reg_id = data.get('reg_id')
        room_id = data.get('room_id')
        
        if not reg_id:
            return jsonify({'error': 'Missing reg_id'}), 400
        
        # 获取挂号记录
        reg = Registration.query.get(reg_id)
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
        
        if reg.status not in ['待诊']:
            return jsonify({'error': 'Patient is not waiting'}), 409
        
        # 如果没有提供诊室ID，从排班中获取
        if not room_id:
            schedule = Schedule.query.get(reg.schedule_id)
            if schedule:
                room_id = schedule.room_id
        
        # 创建或更新分诊记录，状态设为"已进入"（表示已进入诊室候诊区）
        triage = TriageRecord.query.filter_by(
            patient_id=reg.patient_id,
            waiting_room_id=reg.waiting_room_id
        ).order_by(TriageRecord.triage_time.desc()).first()
        
        if triage:
            triage.call_status = '已进入'
            triage.triage_time = datetime.now()
            if room_id:
                triage.room_id = room_id
        else:
            # 创建新的分诊记录
            if not room_id:
                return jsonify({'error': 'room_id is required'}), 400
            
            triage = TriageRecord(
                patient_id=reg.patient_id,
                waiting_room_id=reg.waiting_room_id,
                room_id=room_id,
                call_status='已进入'
            )
            db.session.add(triage)
        
        # 更新挂号状态为"就诊中"（此时医生页面才能看到）
        reg.status = '就诊中'
        
        db.session.commit()
        
        return jsonify({
            'message': 'Patient called successfully',
            'triage_id': triage.triage_id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/waiting/skip', methods=['POST'])
def skip_patient():
    """
    过号处理
    参数：reg_id
    """
    try:
        data = request.json
        reg_id = data.get('reg_id')
        
        if not reg_id:
            return jsonify({'error': 'Missing reg_id'}), 400
        
        reg = Registration.query.get(reg_id)
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
        
        # 更新分诊记录为过号
        triage = TriageRecord.query.filter_by(
            patient_id=reg.patient_id,
            waiting_room_id=reg.waiting_room_id
        ).order_by(TriageRecord.triage_time.desc()).first()
        
        if triage:
            triage.call_status = '过号'
        
        # 挂号状态改为复诊（过号后可以重新排队）
        reg.status = '复诊'
        
        db.session.commit()
        
        return jsonify({'message': 'Patient skipped'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/waiting/confirm-enter', methods=['POST'])
def confirm_enter():
    """
    确认患者进入诊室（已废弃，功能合并到call_patient）
    参数：reg_id
    """
    try:
        data = request.json
        reg_id = data.get('reg_id')
        
        if not reg_id:
            return jsonify({'error': 'Missing reg_id'}), 400
        
        reg = Registration.query.get(reg_id)
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
        
        # 更新分诊记录为已进入
        triage = TriageRecord.query.filter_by(
            patient_id=reg.patient_id,
            waiting_room_id=reg.waiting_room_id
        ).order_by(TriageRecord.triage_time.desc()).first()
        
        if triage:
            triage.call_status = '已进入'
        
        # 更新挂号状态为就诊中
        reg.status = '就诊中'
        
        db.session.commit()
        
        return jsonify({'message': 'Patient entered consultation room'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/waiting/stats/<int:waiting_room_id>', methods=['GET'])
def get_waiting_stats(waiting_room_id):
    """
    获取候诊室统计信息
    返回：候诊人数、平均等待时间、今日完成数、过号人数
    """
    try:
        today = date.today()
        
        # 候诊人数
        waiting_count = Registration.query.filter(
            Registration.waiting_room_id == waiting_room_id,
            Registration.status.in_(['待诊', '就诊中'])
        ).count()
        
        # 今日完成数
        completed_today = Registration.query.filter(
            Registration.waiting_room_id == waiting_room_id,
            func.date(Registration.reg_time) == today,
            Registration.status == '已完成'
        ).count()
        
        # 过号人数（今日）
        skipped_count = db.session.query(TriageRecord).join(
            Registration,
            and_(
                TriageRecord.patient_id == Registration.patient_id,
                TriageRecord.waiting_room_id == Registration.waiting_room_id
            )
        ).filter(
            TriageRecord.waiting_room_id == waiting_room_id,
            func.date(TriageRecord.triage_time) == today,
            TriageRecord.call_status == '过号'
        ).count()
        
        # 平均等待时间（当前候诊队列）
        waiting_regs = Registration.query.filter(
            Registration.waiting_room_id == waiting_room_id,
            Registration.status.in_(['待诊', '就诊中'])
        ).all()
        
        avg_wait_time = 0
        if waiting_regs:
            total_wait = sum([
                int((datetime.now() - reg.reg_time).total_seconds() / 60) 
                for reg in waiting_regs if reg.reg_time
            ])
            avg_wait_time = int(total_wait / len(waiting_regs))
        
        return jsonify({
            'waitingCount': waiting_count,
            'avgWaitTime': avg_wait_time,
            'completedToday': completed_today,
            'skippedCount': skipped_count
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================
# 5. Schedule API - 排班管理
# ============================================

@admin_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """
    获取排班列表 (支持搜索和分页)
    参数：date, dept_id, page, pageSize
    """
    try:
        # 获取查询参数
        date_str = request.args.get('date', '')
        dept_id = request.args.get('dept_id', '')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('pageSize', 10))
        
        # 构建查询
        query = db.session.query(
            Schedule,
            Doctor.name.label('doctor_name'),
            Department.dept_name,
            ConsultationRoom.room_number
        ).join(
            Doctor, Schedule.doctor_id == Doctor.doctor_id
        ).join(
            Department, Schedule.dept_id == Department.dept_id
        ).join(
            ConsultationRoom, Schedule.room_id == ConsultationRoom.room_id
        )
        
        # 应用过滤条件
        if date_str:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            query = query.filter(Schedule.work_date == target_date)
        
        if dept_id:
            query = query.filter(Schedule.dept_id == int(dept_id))
        
        # 排序：按日期和时段
        query = query.order_by(Schedule.work_date.desc(), Schedule.shift_type.asc())
        
        # 分页
        total = query.count()
        schedules = query.offset((page - 1) * page_size).limit(page_size).all()
        
        result = []
        for schedule, doctor_name, dept_name, room_number in schedules:
            result.append({
                'schedule_id': schedule.schedule_id,
                'work_date': schedule.work_date.strftime('%Y-%m-%d'),
                'shift_type': schedule.shift_type,
                'doctor_id': schedule.doctor_id,
                'doctor_name': doctor_name,
                'dept_id': schedule.dept_id,
                'dept_name': dept_name,
                'room_id': schedule.room_id,
                'room_number': room_number,
                'total_quota': schedule.total_quota,
                'left_quota': schedule.left_quota,
                'status': 1 if schedule.status else 0
            })
        
        return jsonify({
            'list': result,
            'total': total,
            'page': page,
            'pageSize': page_size
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/schedules', methods=['POST'])
def create_schedule():
    """
    新增排班
    参数：dept_id, doctor_id, room_id, work_date, shift_type, total_quota
    """
    try:
        data = request.json
        dept_id = data.get('dept_id')
        doctor_id = data.get('doctor_id')
        room_id = data.get('room_id')
        work_date_str = data.get('work_date')
        shift_type = data.get('shift_type')
        total_quota = data.get('total_quota', 30)
        
        if not all([dept_id, doctor_id, room_id, work_date_str, shift_type]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # 转换日期
        work_date = datetime.strptime(work_date_str, '%Y-%m-%d').date()
        
        # 检查是否已存在相同的排班（同一医生、同一天、同一时段）
        existing = Schedule.query.filter_by(
            doctor_id=doctor_id,
            work_date=work_date,
            shift_type=shift_type
        ).first()
        
        if existing:
            return jsonify({'error': 'Schedule already exists for this doctor at this time'}), 409
        
        # 创建排班
        new_schedule = Schedule(
            dept_id=dept_id,
            doctor_id=doctor_id,
            room_id=room_id,
            work_date=work_date,
            shift_type=shift_type,
            total_quota=total_quota,
            left_quota=total_quota,
            status=True
        )
        
        db.session.add(new_schedule)
        db.session.commit()
        
        return jsonify({
            'message': 'Schedule created successfully',
            'schedule_id': new_schedule.schedule_id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/schedules/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """
    修改排班
    参数：dept_id, doctor_id, room_id, work_date, shift_type, total_quota
    """
    try:
        data = request.json
        schedule = Schedule.query.get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        # 更新字段
        if 'dept_id' in data:
            schedule.dept_id = data['dept_id']
        
        if 'doctor_id' in data:
            schedule.doctor_id = data['doctor_id']
        
        if 'room_id' in data:
            schedule.room_id = data['room_id']
        
        if 'work_date' in data:
            schedule.work_date = datetime.strptime(data['work_date'], '%Y-%m-%d').date()
        
        if 'shift_type' in data:
            schedule.shift_type = data['shift_type']
        
        if 'total_quota' in data:
            new_total = data['total_quota']
            # 调整剩余号源
            used_quota = schedule.total_quota - schedule.left_quota
            schedule.total_quota = new_total
            schedule.left_quota = max(0, new_total - used_quota)
        
        db.session.commit()
        
        return jsonify({'message': 'Schedule updated successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/schedules/<int:schedule_id>/toggle-status', methods=['POST'])
def toggle_schedule_status(schedule_id):
    """
    切换排班状态（正常/停诊）
    """
    try:
        schedule = Schedule.query.get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        # 切换状态
        schedule.status = not schedule.status
        
        db.session.commit()
        
        return jsonify({
            'message': 'Schedule status toggled successfully',
            'status': 1 if schedule.status else 0
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/schedules/<int:schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """
    删除排班
    注意：只能删除没有挂号记录的排班
    """
    try:
        schedule = Schedule.query.get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        # 检查是否有挂号记录
        reg_count = Registration.query.filter_by(schedule_id=schedule_id).count()
        if reg_count > 0:
            return jsonify({'error': 'Cannot delete schedule with registrations'}), 409
        
        db.session.delete(schedule)
        db.session.commit()
        
        return jsonify({'message': 'Schedule deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============================================
# 6. 辅助数据API - 用于排班管理
# ============================================

@admin_bp.route('/departments', methods=['GET'])
def get_departments():
    """获取科室列表"""
    try:
        depts = Department.query.all()
        result = [{
            'dept_id': d.dept_id,
            'dept_name': d.dept_name,
            'description': d.description
        } for d in depts]
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors', methods=['GET'])
def get_doctors():
    """
    获取医生列表
    参数：dept_id (可选，按科室筛选)
    """
    try:
        dept_id = request.args.get('dept_id', '')
        
        query = Doctor.query.filter_by(status=True)
        
        if dept_id:
            query = query.filter_by(dept_id=int(dept_id))
        
        doctors = query.all()
        
        result = [{
            'doctor_id': d.doctor_id,
            'name': d.name,
            'gender': d.gender,
            'dept_id': d.dept_id,
            'title': d.title,
            'education': d.education,
            'specialty': d.specialty
        } for d in doctors]
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/consultation-rooms', methods=['GET'])
def get_consultation_rooms():
    """获取诊室列表"""
    try:
        rooms = ConsultationRoom.query.all()
        result = [{
            'room_id': r.room_id,
            'room_number': r.room_number,
            'equipment': r.equipment
        } for r in rooms]
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

