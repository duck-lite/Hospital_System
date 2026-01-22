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
    # 从请求参数中获取医生ID
    current_doctor_id = request.args.get('doctor_id', type=int)
    
    if not current_doctor_id:
        return jsonify({'error': 'Missing doctor_id parameter'}), 400
    
    # 新逻辑：只显示状态为"就诊中"的患者（即管理员已呼叫进入诊室的患者）
    # 联表查询: Registration -> Schedule -> Patient -> TriageRecord
    # 筛选: 指定医生, 状态为 '就诊中'
    # 排序: 按 queue_number 排序
    
    results = db.session.query(Registration, Patient, TriageRecord.call_status).\
        join(Schedule, Registration.schedule_id == Schedule.schedule_id).\
        join(Patient, Registration.patient_id == Patient.patient_id).\
        outerjoin(TriageRecord, (Registration.patient_id == TriageRecord.patient_id) & 
                               (Registration.waiting_room_id == TriageRecord.waiting_room_id)).\
        filter(Schedule.doctor_id == current_doctor_id).\
        filter(Registration.status == '就诊中').\
        order_by(Registration.queue_number.asc()).all()
        
    response_data = []
    
    for reg, patient, call_status in results:
        # 根据 call_status 判断前端显示状态
        # 已进入 -> entered (医生还未呼叫)
        # 正在呼叫 -> calling (医生已呼叫)
        frontend_status = 'entered'
        if call_status == '正在呼叫':
            frontend_status = 'calling'
        elif call_status == '过号':
            frontend_status = 'passed'
        elif call_status == '已进入':
            frontend_status = 'entered'
        
        response_data.append({
            'id': reg.reg_id,
            'regId': reg.reg_id,
            'patientId': patient.patient_id,
            'name': patient.name,
            'gender': patient.gender,
            'age': calculate_age(patient.birth_date, patient.id_card),
            'idCard': patient.id_card,
            'regStatus': reg.status,
            'callStatus': frontend_status,
            'regTime': reg.reg_time.strftime('%Y-%m-%d %H:%M:%S') if reg.reg_time else '',
            'queueNo': reg.queue_number
        })
        
    return jsonify(response_data)

# API 2: 医生呼叫患者
@doctor_bp.route('/patients/call', methods=['POST'])
def call_patient():
    """
    医生呼叫患者
    前提：患者状态必须是"就诊中"（即管理员已呼叫进入）
    操作：将 triage_record 的 call_status 改为"正在呼叫"
    允许：即使患者已经是"正在呼叫"状态，也可以重复呼叫
    """
    data = request.json
    reg_id = data.get('reg_id') or data.get('regId')
    
    if not reg_id:
        return jsonify({'error': 'Missing reg_id'}), 400
        
    try:
        # 开启事务并锁定行
        reg = Registration.query.filter_by(reg_id=reg_id).with_for_update().first()
        
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
            
        if reg.status != '就诊中':
             return jsonify({'error': 'Patient is not in consultation status'}), 409
             
        # 查找最新的 TriageRecord
        triage = TriageRecord.query.filter_by(
            patient_id=reg.patient_id, 
            waiting_room_id=reg.waiting_room_id
        ).order_by(TriageRecord.triage_time.desc()).first()
        
        if not triage:
            return jsonify({'error': 'Triage record not found'}), 404
        
        # 允许从"已进入"或"正在呼叫"状态都可以呼叫（移除状态检查）
        # 更新 TriageRecord 状态为"正在呼叫"
        triage.call_status = '正在呼叫'
        triage.triage_time = datetime.datetime.now()
            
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
            
            # 3. 删除 TriageRecord 记录（本次候诊已完成）
            triage = TriageRecord.query.filter_by(
                patient_id=patient_id,
                waiting_room_id=reg.waiting_room_id
            ).order_by(TriageRecord.triage_time.desc()).first()
            
            if triage:
                db.session.delete(triage)

        db.session.commit()
        
        return jsonify({
            'message': 'Diagnosis submitted successfully', 
            'recordId': new_record.record_id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
