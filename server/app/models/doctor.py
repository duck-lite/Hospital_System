from app import db

# ----------------------------
# 1. 科室表 (Department)
# 对应 database/02_doctor.sql
# ----------------------------
class Department(db.Model):
    __tablename__ = 'department'
    
    dept_id = db.Column(db.Integer, primary_key=True)
    dept_name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    
    # Relationships
    doctors = db.relationship('Doctor', backref='department', lazy=True)
    schedules = db.relationship('Schedule', backref='department', lazy=True)

# ----------------------------
# 2. 诊室表 (ConsultationRoom)
# 对应 database/02_doctor.sql
# ----------------------------
class ConsultationRoom(db.Model):
    __tablename__ = 'consultation_room'
    
    room_id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(20), nullable=False)
    equipment = db.Column(db.Text)
    
    # Relationships
    schedules = db.relationship('Schedule', backref='consultation_room', lazy=True)

# ----------------------------
# 3. 医生表 (Doctor)
# 对应 database/02_doctor.sql
# ----------------------------
class Doctor(db.Model):
    __tablename__ = 'doctor'
    
    doctor_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.Enum('男', '女'), nullable=False)
    dept_id = db.Column(db.Integer, db.ForeignKey('department.dept_id'), nullable=False)
    title = db.Column(db.Enum('主任医师', '副主任医师', '主治医师', '住院医师'), nullable=False)
    education = db.Column(db.Enum('本科', '硕士', '博士', '博士后'), default='博士')
    specialty = db.Column(db.Text)
    reg_fee = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    password = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Boolean, default=True) # 1正常, 0冻结
    
    # Relationships
    schedules = db.relationship('Schedule', backref='doctor', lazy=True)

# ----------------------------
# 4. 医生排班表 (Schedule)
# 对应 database/03_admin.sql (虽然叫医生排班，但定义在03_admin里)
# ----------------------------
class Schedule(db.Model):
    __tablename__ = 'schedule'
    
    schedule_id = db.Column(db.Integer, primary_key=True)
    dept_id = db.Column(db.Integer, db.ForeignKey('department.dept_id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.doctor_id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('consultation_room.room_id'), nullable=False)
    
    work_date = db.Column(db.Date, nullable=False)
    shift_type = db.Column(db.Enum('上午', '下午', '晚间'), nullable=False) # 注意SQL是'晚间'
    total_quota = db.Column(db.Integer, nullable=False, default=30)
    left_quota = db.Column(db.Integer, nullable=False, default=30)
    status = db.Column(db.Boolean, default=True) # 1正常, 0停诊

# ----------------------------
# 5. 医学影像表 (MedicalImaging)
# 对应 database/02_doctor.sql
# ----------------------------
class MedicalImaging(db.Model):
    __tablename__ = 'medical_imaging'
    
    image_id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('medical_record.record_id', ondelete='CASCADE'), nullable=False)
    image_type = db.Column(db.Enum('2D-CT', '2D-XRay', '3D-MRT'), nullable=False)
    
    file_path = db.Column(db.String(255), nullable=False)
    ai_result_path = db.Column(db.String(255))
    confidence = db.Column(db.Float)
    completeness = db.Column(db.Text)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
