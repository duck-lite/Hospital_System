"""
Admin Models
管理员相关的数据模型
注意：大部分模型已在 patient.py 和 doctor.py 中定义
这里只做导入和补充说明
"""

from app.models.patient import Patient, MedicalRecord, WaitingRoom, Registration, TriageRecord
from app.models.doctor import Doctor, Department, ConsultationRoom, Schedule, MedicalImaging

# 管理员模块需要用到的所有模型都已在其他文件中定义
# 这里重新导出，方便 blueprints/admin.py 使用

__all__ = [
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

