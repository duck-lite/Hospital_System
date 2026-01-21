"""
测试脚本 - 验证登录注册和患者模块API
运行前请确保：
1. 数据库已创建并执行了所有SQL文件
2. 数据库中有测试数据（科室、医生、排班等）
3. 后端服务已启动
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def print_response(title, response):
    """打印响应结果"""
    print(f"\n{'='*60}")
    print(f"测试: {title}")
    print(f"状态码: {response.status_code}")
    try:
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except:
        print(f"响应: {response.text}")
    print(f"{'='*60}\n")

def test_patient_register():
    """测试患者注册"""
    url = f"{BASE_URL}/patient/register"
    data = {
        "name": "测试患者",
        "gender": "男",
        "id_card": "110101199001011234",
        "phone": "13800138000",
        "password": "123456",
        "birth_date": "1990-01-01"
    }
    response = requests.post(url, json=data)
    print_response("患者注册", response)
    return response.json().get('patient_id') if response.status_code == 201 else None

def test_patient_login(username="13800138000", password="123456"):
    """测试患者登录"""
    url = f"{BASE_URL}/auth/login"
    data = {
        "username": username,
        "password": password,
        "role": "patient"
    }
    response = requests.post(url, json=data)
    print_response("患者登录", response)
    return response.json().get('user_id') if response.status_code == 200 else None

def test_get_departments():
    """测试获取科室列表"""
    url = f"{BASE_URL}/patient/departments"
    response = requests.get(url)
    print_response("获取科室列表", response)
    return response.json() if response.status_code == 200 else []

def test_get_schedules():
    """测试获取排班列表"""
    url = f"{BASE_URL}/patient/schedules"
    response = requests.get(url)
    print_response("获取排班列表", response)
    return response.json() if response.status_code == 200 else []

def test_get_waiting_rooms():
    """测试获取候诊室列表"""
    url = f"{BASE_URL}/patient/waiting-rooms"
    response = requests.get(url)
    print_response("获取候诊室列表", response)
    return response.json() if response.status_code == 200 else []

def test_register_appointment(patient_id, schedule_id, waiting_room_id):
    """测试患者挂号"""
    url = f"{BASE_URL}/patient/register-appointment"
    data = {
        "patient_id": patient_id,
        "schedule_id": schedule_id,
        "waiting_room_id": waiting_room_id
    }
    response = requests.post(url, json=data)
    print_response("患者挂号", response)
    return response.json().get('reg_id') if response.status_code == 201 else None

def test_get_my_registrations(patient_id):
    """测试获取我的挂号记录"""
    url = f"{BASE_URL}/patient/my-registrations/{patient_id}"
    response = requests.get(url)
    print_response("获取我的挂号记录", response)

def test_get_profile(patient_id):
    """测试获取个人信息"""
    url = f"{BASE_URL}/patient/profile/{patient_id}"
    response = requests.get(url)
    print_response("获取个人信息", response)

def test_doctor_login(username="1", password="123456"):
    """测试医生登录"""
    url = f"{BASE_URL}/auth/login"
    data = {
        "username": username,
        "password": password,
        "role": "doctor"
    }
    response = requests.post(url, json=data)
    print_response("医生登录", response)

def test_admin_login(username="admin", password="123456"):
    """测试管理员登录"""
    url = f"{BASE_URL}/auth/login"
    data = {
        "username": username,
        "password": password,
        "role": "admin"
    }
    response = requests.post(url, json=data)
    print_response("管理员登录", response)

def main():
    """主测试流程"""
    print("\n" + "="*60)
    print("开始测试医院管理系统 - 登录注册和患者模块")
    print("="*60)
    
    # 1. 测试患者注册（可能失败如果已注册）
    print("\n【第1步】测试患者注册...")
    patient_id = test_patient_register()
    
    # 2. 测试患者登录
    print("\n【第2步】测试患者登录...")
    if not patient_id:
        patient_id = test_patient_login()
    else:
        test_patient_login()
    
    if not patient_id:
        print("\n❌ 患者登录失败，无法继续测试")
        return
    
    # 3. 测试获取科室列表
    print("\n【第3步】测试获取科室列表...")
    departments = test_get_departments()
    
    # 4. 测试获取排班列表
    print("\n【第4步】测试获取排班列表...")
    schedules = test_get_schedules()
    
    # 5. 测试获取候诊室列表
    print("\n【第5步】测试获取候诊室列表...")
    waiting_rooms = test_get_waiting_rooms()
    
    # 6. 测试患者挂号（如果有排班和候诊室）
    if schedules and waiting_rooms:
        print("\n【第6步】测试患者挂号...")
        schedule_id = schedules[0]['schedule_id']
        waiting_room_id = waiting_rooms[0]['waiting_room_id']
        test_register_appointment(patient_id, schedule_id, waiting_room_id)
    else:
        print("\n【第6步】跳过挂号测试（无排班或候诊室数据）")
    
    # 7. 测试获取我的挂号记录
    print("\n【第7步】测试获取我的挂号记录...")
    test_get_my_registrations(patient_id)
    
    # 8. 测试获取个人信息
    print("\n【第8步】测试获取个人信息...")
    test_get_profile(patient_id)
    
    # 9. 测试医生登录
    print("\n【第9步】测试医生登录...")
    test_doctor_login()
    
    # 10. 测试管理员登录
    print("\n【第10步】测试管理员登录...")
    test_admin_login()
    
    print("\n" + "="*60)
    print("测试完成！")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ 错误：无法连接到后端服务")
        print("请确保后端服务已启动：cd server && python run.py")
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误：{e}")


