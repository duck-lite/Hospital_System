from flask import Blueprint, jsonify, request
from app import db
from app.models.doctor import Doctor, Schedule
from app.models.patient import Patient, Registration, MedicalRecord, TriageRecord
import datetime

doctor_bp = Blueprint('doctor', __name__)

# Helper to calculate age
def calculate_age(birth_date, id_card=None):
    today = datetime.date.today()
    if birth_date:
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    if id_card and len(id_card) == 18:
        try:
            birth_year = int(id_card[6:10])
            birth_month = int(id_card[10:12])
            birth_day = int(id_card[12:14])
            return today.year - birth_year - ((today.month, today.day) < (birth_month, birth_day))
        except:
            return 0
    return 0

# API 1: 获取候诊队列
@doctor_bp.route('/patients', methods=['GET'])
def get_waiting_list():
    # 假设当前医生ID为1 (实际应从Token获取)
    current_doctor_id = 1
    
    # 联表查询: Registration -> Schedule -> Patient
    # 筛选: 指定医生, 状态为 '待诊' 或 '复诊'
    # 排序: 按 queue_number 排序
    
    # 获取该医生的待诊列表
    # SQL 逻辑: 
    # SELECT r.*, p.*, t.call_status 
    # FROM registration r
    # JOIN schedule s ON r.schedule_id = s.schedule_id
    # JOIN patient p ON r.patient_id = p.patient_id
    # LEFT JOIN triage_record t ON r.patient_id = t.patient_id AND r.waiting_room_id = t.waiting_room_id 
    # WHERE s.doctor_id = 1 AND r.status IN ('待诊', '复诊')
    # ORDER BY r.queue_number ASC
    
    results = db.session.query(Registration, Patient, TriageRecord.call_status).\
        join(Schedule, Registration.schedule_id == Schedule.schedule_id).\
        join(Patient, Registration.patient_id == Patient.patient_id).\
        outerjoin(TriageRecord, (Registration.patient_id == TriageRecord.patient_id) & 
                               (Registration.waiting_room_id == TriageRecord.waiting_room_id)).\
        filter(Schedule.doctor_id == current_doctor_id).\
        filter(Registration.status.in_(['待诊', '复诊'])).\
        order_by(Registration.queue_number.asc()).all()
        
    response_data = []
    
    for reg, patient, call_status in results:
        response_data.append({
            'id': reg.reg_id,
            'regId': reg.reg_id,
            'patientId': patient.patient_id,
            'name': patient.name,
            'gender': patient.gender,
            'age': calculate_age(patient.birth_date, patient.id_card),
            'idCard': patient.id_card,
            'regStatus': reg.status,
            'callStatus': 'waiting' if not call_status else ('calling' if call_status == '正在呼叫' else 'waiting'), 
            # 前端 callStatus: waiting, calling, passed, entered
            # 数据库 call_status: 正在呼叫, 过号, 已进入
            'regTime': reg.reg_time.strftime('%Y-%m-%d %H:%M:%S') if reg.reg_time else '',
            'queueNo': reg.queue_number
        })
        
    return jsonify(response_data)

# API 2: 呼叫患者 (模拟并发锁)
@doctor_bp.route('/patients/call', methods=['POST'])
def call_patient():
    data = request.json
    reg_id = data.get('reg_id') or data.get('regId')
    
    if not reg_id:
        return jsonify({'error': 'Missing reg_id'}), 400
        
    try:
        # 开启事务并锁定行
        reg = Registration.query.filter_by(reg_id=reg_id).with_for_update().first()
        
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
            
        if reg.status not in ['待诊', '复诊']:
             return jsonify({'error': 'Patient status is not waiting'}), 409
             
        # 更新 Registration 状态
        reg.status = '就诊中'
        
        # 可选: 更新或创建 TriageRecord 状态为 '正在呼叫'
        # 这里为了简化，只更新挂号单状态，前端显示“正在呼叫”通常是 UI 效果
        # 如果需要持久化呼叫状态，应该去更新 TriageRecord
        
        # 查找最新的 TriageRecord
        triage = TriageRecord.query.filter_by(
            patient_id=reg.patient_id, 
            waiting_room_id=reg.waiting_room_id
        ).order_by(TriageRecord.triage_time.desc()).first()
        
        if triage:
            triage.call_status = '正在呼叫'
            
        db.session.commit()
        
        return jsonify({'message': 'Call success', 'status': 'calling'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# API 3: 获取历史病历 (用于右侧抽屉)
@doctor_bp.route('/patient/<int:patient_id>/history', methods=['GET'])
def get_patient_history(patient_id):
    records = MedicalRecord.query.filter_by(patient_id=patient_id).order_by(MedicalRecord.create_time.desc()).all()
    
    history_list = []
    for r in records:
        # 获取医生姓名
        doc_name = "Unknown"
        if r.doctor_id:
            doctor = Doctor.query.get(r.doctor_id)
            if doctor:
                doc_name = doctor.name
            
        history_list.append({
            'date': r.create_time.strftime('%Y-%m-%d') if r.create_time else '',
            'diagnosis': r.diagnosis, 
            'type': 'primary', 
            'chiefComplaint': r.chief_complaint,
            'presentIllness': r.present_illness,
            'diagnosisResult': r.diagnosis,
            'prescription': r.prescription,
            'doctor': f"Dr. {doc_name}"
        })
        
    return jsonify(history_list)

# API 4: 提交病历 (完成就诊)
@doctor_bp.route('/diagnose/submit', methods=['POST'])
def submit_diagnosis():
    data = request.json
    
    reg_id = data.get('regId')
    patient_id = data.get('patientId')
    
    # 字段名转换 camelCase -> snake_case
    chief_complaint = data.get('chiefComplaint')
    present_illness = data.get('presentIllness')
    diagnosis = data.get('diagnosis') or data.get('preDiagnosis')
    prescription = data.get('prescription')
    
    # 模拟当前医生
    doctor_id = 1
    
    if not reg_id or not patient_id:
        return jsonify({'error': 'Missing required fields (regId, patientId)'}), 400
        
    try:
        # 1. 创建病历记录 (不再需要 reg_id)
        new_record = MedicalRecord(
            patient_id=patient_id,
            doctor_id=doctor_id,
            chief_complaint=chief_complaint,
            present_illness=present_illness,
            diagnosis=diagnosis,
            prescription=prescription
        )
        db.session.add(new_record)
        
        # 2. 更新挂号单状态为 '已完成'
        reg = Registration.query.get(reg_id)
        if reg:
            reg.status = '已完成'
            
        # 3. 更新 TriageRecord 为 '已进入' 或结束状态 (可选)
        if reg:
            triage = TriageRecord.query.filter_by(
                patient_id=patient_id,
                waiting_room_id=reg.waiting_room_id
            ).order_by(TriageRecord.triage_time.desc()).first()
            if triage:
                triage.call_status = '已进入'

        db.session.commit()
        
        return jsonify({
            'message': 'Diagnosis submitted successfully', 
            'recordId': new_record.record_id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
