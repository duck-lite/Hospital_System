"""
Admin Models
管理员相关的数据模型
"""

from app import db
from app.models.patient import Patient, MedicalRecord, WaitingRoom, Registration, TriageRecord
from app.models.doctor import Doctor, Department, ConsultationRoom, Schedule, MedicalImaging

# ----------------------------
# 系统角色表 (SysRole)
# 对应 database/00_base.sql
# ----------------------------
class SysRole(db.Model):
    __tablename__ = 'sys_role'
    
    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(20), nullable=False)
    description = db.Column(db.String(100))
    
    # Relationships
    admins = db.relationship('Admin', backref='role', lazy=True)

# ----------------------------
# 管理员表 (Admin)
# 对应 database/00_base.sql 中的 sys_admin 表
# ----------------------------
class Admin(db.Model):
    __tablename__ = 'admin'
    
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('sys_role.role_id'), default=1)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

# 管理员模块需要用到的所有模型
__all__ = [
    'Admin',
    'SysRole',
    'Patient',
    'MedicalRecord', 
    'WaitingRoom',
    'Registration',
    'TriageRecord',
    'Doctor',
    'Department',
    'ConsultationRoom',
    'Schedule',
    'MedicalImaging'
]

