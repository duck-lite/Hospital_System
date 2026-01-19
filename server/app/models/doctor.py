from app import db

# 对应数据库中的 doctor 表
class Doctor(db.Model):
    __tablename__ = 'doctor'

    doctor_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.Enum('男', '女'), nullable=False)
    dept_id = db.Column(db.Integer, db.ForeignKey('department.dept_id'), nullable=False)
    title = db.Column(db.Enum('主任医师', '副主任医师', '主治医师', '住院医师'), nullable=False)
    education = db.Column(db.String(20))
    specialty = db.Column(db.Text)
    reg_fee = db.Column(db.Numeric(10, 2), default=0.00)
    password = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Boolean, default=True) # 1正常, 0冻结

    # 建立关系 (方便查询)：一个医生对应多个排班
    # schedules = db.relationship('Schedule', backref='doctor', lazy=True)

# 对应数据库中的 medical_imaging 表 (你的AI核心)
class MedicalImaging(db.Model):
    __tablename__ = 'medical_imaging'

    image_id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('medical_record.record_id'), nullable=False)
    image_type = db.Column(db.Enum('2D-CT', '2D-XRay', '3D-MRT'), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    ai_result_path = db.Column(db.String(255))
    confidence = db.Column(db.Float)
    completeness = db.Column(db.Text)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

# 对应数据库中的 department 表
class Department(db.Model):
    __tablename__ = 'department'
    dept_id = db.Column(db.Integer, primary_key=True)
    dept_name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)