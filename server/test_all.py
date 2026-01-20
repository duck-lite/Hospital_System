import requests
import json
import sys

# 这是一个“真”测试，它会连接你正在运行的服务器
# 必须先在一个终端运行 python run.py
BASE_URL = "http://127.0.0.1:5000/api/doctor"

def run_test():
    print(">>> 开始全流程实战测试 (Captain Xu) <<<\n")
    print("注意：请确保另一个终端里的 'python run.py' 正在运行！\n")

    s = requests.Session()

    # ----------------------------------------------------
    # 1. 获取候诊队列 (GET)
    # ----------------------------------------------------
    print("[1] 正在连接服务器获取候诊队列...")
    try:
        res = s.get(f"{BASE_URL}/patients")
    except Exception as e:
        print(f"    [ERROR] 无法连接服务器！请检查 python run.py 是否运行。错误: {e}")
        return

    if res.status_code == 200:
        data = res.json().get('data', [])
        print(f"    [PASS] 成功连接! 当前候诊人数: {len(data)}")
        
        if len(data) == 0:
            print("    [WARNING] 队列为空，无法继续测试呼叫功能。请检查数据库是否有'待诊'数据。")
            return
        
        # 提取第一个患者的信息
        first_patient = data[0]
        # 兼容处理：尝试获取 reg_id 或 regId
        reg_id = first_patient.get('reg_id') or first_patient.get('regId') or first_patient.get('id')
        patient_id = first_patient.get('patient_id') or first_patient.get('patientId')
        
        print(f"    -> 选中测试目标: 挂号单ID={reg_id}, 患者ID={patient_id}, 姓名={first_patient.get('name')}")
    else:
        print(f"    [FAIL] 服务器返回错误: {res.status_code}, 内容: {res.text}")
        return

    # ----------------------------------------------------
    # 2. 呼叫患者 (POST)
    # ----------------------------------------------------
    print("\n[2] 测试呼叫患者...")
    try:
        # 发送真实的 HTTP 请求
        call_payload = {"regId": reg_id} # 尝试驼峰命名，如果后端是蛇形，改成 reg_id
        res = s.post(f"{BASE_URL}/patients/call", json=call_payload)
        
        if res.status_code == 200:
            print(f"    [PASS] 呼叫成功! 后端返回: {res.json().get('msg')}")
        elif res.status_code == 409:
            print("    [PASS] (并发锁生效) 患者已被其他医生呼叫。")
        else:
            print(f"    [FAIL] 呼叫失败: {res.text}")
    except Exception as e:
        print(f"    [ERROR] {e}")

    # ----------------------------------------------------
    # 3. 提交诊断 (POST)
    # ----------------------------------------------------
    print("\n[3] 测试提交诊断...")
    try:
        diagnose_payload = {
            "regId": reg_id,         
            "patientId": patient_id, 
            "chiefComplaint": "自动化测试主诉：头痛",
            "presentIllness": "自动化测试现病史：持续3天",
            "diagnosis": "测试诊断：普通感冒",
            "prescription": "测试处方：多喝热水"
        }
        res = s.post(f"{BASE_URL}/diagnose/submit", json=diagnose_payload)
        
        if res.status_code == 200:
            print(f"    [PASS] 提交诊断成功! 流程闭环完成。")
        else:
            print(f"    [FAIL] 提交失败: {res.text}")
    except Exception as e:
        print(f"    [ERROR] {e}")

if __name__ == "__main__":
    run_test()