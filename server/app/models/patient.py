from app import db

# ----------------------------
# 1. 患者表 (Patient)
# 对应 database/01_patient.sql
# ----------------------------
class Patient(db.Model):
    __tablename__ = 'patient'
    
    patient_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.Enum('男', '女'), nullable=False)
    id_card = db.Column(db.String(18), unique=True, nullable=False)
    phone = db.Column(db.String(11), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    birth_date = db.Column(db.Date)
    reg_time = db.Column(db.DateTime, server_default=db.func.now())
    status = db.Column(db.Boolean, default=True) # 1正常, 0冻结
    
    # Relationships
    registrations = db.relationship('Registration', backref='patient', lazy=True)
    medical_records = db.relationship('MedicalRecord', backref='patient', lazy=True)
    triage_records = db.relationship('TriageRecord', backref='patient', lazy=True)

# ----------------------------
# 2. 病历表 (MedicalRecord)
# 对应 database/01_patient.sql
# ----------------------------
class MedicalRecord(db.Model):
    __tablename__ = 'medical_record'
    
    record_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.patient_id', ondelete='CASCADE'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.doctor_id')) # 允许为空
    
    chief_complaint = db.Column(db.Text) # 主诉
    present_illness = db.Column(db.Text) # 现病史
    diagnosis = db.Column(db.Text)       # 初步诊断
    prescription = db.Column(db.Text)    # 处方内容
    create_time = db.Column(db.DateTime, server_default=db.func.now())
    
    # Relationships
    imagings = db.relationship('MedicalImaging', backref='medical_record', lazy=True)

# ----------------------------
# 3. 候诊室表 (WaitingRoom)
# 对应 database/03_admin.sql
# ----------------------------
class WaitingRoom(db.Model):
    __tablename__ = 'waiting_room'
    
    waiting_room_id = db.Column(db.Integer, primary_key=True)
    room_name = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100))
    max_capacity = db.Column(db.Integer, default=100)
    
    # Relationships
    registrations = db.relationship('Registration', backref='waiting_room', lazy=True)
    triage_records = db.relationship('TriageRecord', backref='waiting_room', lazy=True)

# ----------------------------
# 4. 挂号单表 (Registration)
# 对应 database/03_admin.sql
# ----------------------------
class Registration(db.Model):
    __tablename__ = 'registration'
    
    reg_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.patient_id'), nullable=False)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedule.schedule_id'), nullable=False)
    waiting_room_id = db.Column(db.Integer, db.ForeignKey('waiting_room.waiting_room_id'), nullable=False)
    
    reg_time = db.Column(db.DateTime, server_default=db.func.now())
    queue_number = db.Column(db.String(10), nullable=False) # 排队序号(如 A001)
    status = db.Column(
        db.Enum('待诊','复诊','就诊中','已完成','已退号','已过期'), 
        nullable=False, 
        default='待诊'
    )

# ----------------------------
# 5. 候诊分诊记录表 (TriageRecord)
# 对应 database/03_admin.sql
# ----------------------------
class TriageRecord(db.Model):
    __tablename__ = 'triage_record'
    
    triage_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.patient_id'), nullable=False)
    waiting_room_id = db.Column(db.Integer, db.ForeignKey('waiting_room.waiting_room_id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('consultation_room.room_id'), nullable=False)
    
    triage_time = db.Column(db.DateTime, server_default=db.func.now())
    call_status = db.Column(
        db.Enum('正在呼叫','过号','已进入'), 
        nullable=False, 
        default='正在呼叫'
    )
    est_wait_time = db.Column(db.Integer, default=0)
