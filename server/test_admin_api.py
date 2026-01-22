"""
Admin API 测试脚本
用于测试所有管理员模块的API接口
"""

import requests
import json
from datetime import datetime, timedelta

# 基础URL
BASE_URL = "http://localhost:5000/api/admin"

# 颜色输出
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠ {msg}{Colors.END}")

def test_api(name, method, url, data=None, params=None):
    """测试API接口"""
    print_info(f"测试: {name}")
    try:
        if method == 'GET':
            response = requests.get(url, params=params)
        elif method == 'POST':
            response = requests.post(url, json=data)
        elif method == 'PUT':
            response = requests.put(url, json=data)
        elif method == 'DELETE':
            response = requests.delete(url)
        
        if response.status_code in [200, 201]:
            print_success(f"{name} - 成功 (状态码: {response.status_code})")
            return response.json()
        else:
            print_error(f"{name} - 失败 (状态码: {response.status_code})")
            print(f"  响应: {response.text}")
            return None
    except Exception as e:
        print_error(f"{name} - 异常: {str(e)}")
        return None

def main():
    print("\n" + "="*60)
    print("Admin API 测试开始")
    print("="*60 + "\n")
    
    # ============================================
    # 1. Dashboard API 测试
    # ============================================
    print("\n" + "-"*60)
    print("1. Dashboard API 测试")
    print("-"*60)
    
    test_api(
        "获取仪表盘统计数据",
        "GET",
        f"{BASE_URL}/dashboard/stats"
    )
    
    test_api(
        "获取候诊室实时状态",
        "GET",
        f"{BASE_URL}/dashboard/waiting-rooms"
    )
    
    test_api(
        "获取今日排班概览",
        "GET",
        f"{BASE_URL}/dashboard/today-schedules"
    )
    
    # ============================================
    # 2. 辅助数据API 测试
    # ============================================
    print("\n" + "-"*60)
    print("2. 辅助数据API 测试")
    print("-"*60)
    
    patients = test_api(
        "获取患者列表",
        "GET",
        f"{BASE_URL}/patients"
    )
    
    departments = test_api(
        "获取科室列表",
        "GET",
        f"{BASE_URL}/departments"
    )
    
    doctors = test_api(
        "获取医生列表",
        "GET",
        f"{BASE_URL}/doctors"
    )
    
    rooms = test_api(
        "获取诊室列表",
        "GET",
        f"{BASE_URL}/consultation-rooms"
    )
    
    waiting_rooms = test_api(
        "获取候诊室列表",
        "GET",
        f"{BASE_URL}/waiting-rooms"
    )
    
    available_schedules = test_api(
        "获取可用排班列表",
        "GET",
        f"{BASE_URL}/schedules/available"
    )
    
    # ============================================
    # 3. Schedule API 测试
    # ============================================
    print("\n" + "-"*60)
    print("3. Schedule API 测试")
    print("-"*60)
    
    # 获取排班列表
    schedules_data = test_api(
        "获取排班列表",
        "GET",
        f"{BASE_URL}/schedules",
        params={'page': 1, 'pageSize': 10}
    )
    
    # 新增排班（需要有效的数据）
    if departments and doctors and rooms:
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        new_schedule_data = {
            'dept_id': departments[0]['dept_id'] if departments else 1,
            'doctor_id': doctors[0]['doctor_id'] if doctors else 1,
            'room_id': rooms[0]['room_id'] if rooms else 1,
            'work_date': tomorrow,
            'shift_type': '下午',
            'total_quota': 25
        }
        
        new_schedule = test_api(
            "新增排班",
            "POST",
            f"{BASE_URL}/schedules",
            data=new_schedule_data
        )
        
        # 如果新增成功，测试修改和删除
        if new_schedule and 'schedule_id' in new_schedule:
            schedule_id = new_schedule['schedule_id']
            
            # 修改排班
            test_api(
                "修改排班",
                "PUT",
                f"{BASE_URL}/schedules/{schedule_id}",
                data={'total_quota': 30}
            )
            
            # 切换状态
            test_api(
                "切换排班状态",
                "POST",
                f"{BASE_URL}/schedules/{schedule_id}/toggle-status"
            )
            
            # 删除排班
            test_api(
                "删除排班",
                "DELETE",
                f"{BASE_URL}/schedules/{schedule_id}"
            )
    
    # ============================================
    # 4. Registration API 测试
    # ============================================
    print("\n" + "-"*60)
    print("4. Registration API 测试")
    print("-"*60)
    
    # 获取挂号列表
    registrations_data = test_api(
        "获取挂号列表",
        "GET",
        f"{BASE_URL}/registrations",
        params={'page': 1, 'pageSize': 10}
    )
    
    # 新增挂号（需要有效的数据）
    if patients and available_schedules and waiting_rooms:
        new_reg_data = {
            'patient_id': patients[0]['patient_id'] if patients else 1,
            'schedule_id': available_schedules[0]['schedule_id'] if available_schedules else 1,
            'waiting_room_id': waiting_rooms[0]['waiting_room_id'] if waiting_rooms else 1
        }
        
        new_reg = test_api(
            "新增挂号",
            "POST",
            f"{BASE_URL}/registrations",
            data=new_reg_data
        )
        
        # 如果新增成功，测试修改和退号
        if new_reg and 'reg_id' in new_reg:
            reg_id = new_reg['reg_id']
            
            # 修改挂号
            if len(waiting_rooms) > 1:
                test_api(
                    "修改挂号",
                    "PUT",
                    f"{BASE_URL}/registrations/{reg_id}",
                    data={'waiting_room_id': waiting_rooms[1]['waiting_room_id']}
                )
            
            # 退号
            test_api(
                "退号",
                "POST",
                f"{BASE_URL}/registrations/{reg_id}/cancel"
            )
    
    # ============================================
    # 5. Waiting & Triage API 测试
    # ============================================
    print("\n" + "-"*60)
    print("5. Waiting & Triage API 测试")
    print("-"*60)
    
    if waiting_rooms:
        waiting_room_id = waiting_rooms[0]['waiting_room_id']
        
        # 获取候诊队列
        queue_data = test_api(
            "获取候诊队列",
            "GET",
            f"{BASE_URL}/waiting/queue/{waiting_room_id}"
        )
        
        # 获取统计信息
        test_api(
            "获取候诊室统计信息",
            "GET",
            f"{BASE_URL}/waiting/stats/{waiting_room_id}"
        )
        
        # 如果有候诊患者，测试呼叫、过号、确认进入
        if queue_data and len(queue_data) > 0:
            first_patient = queue_data[0]
            reg_id = first_patient['reg_id']
            
            # 呼叫患者
            call_result = test_api(
                "呼叫患者",
                "POST",
                f"{BASE_URL}/waiting/call",
                data={'reg_id': reg_id}
            )
            
            if call_result:
                # 确认进入
                test_api(
                    "确认进入诊室",
                    "POST",
                    f"{BASE_URL}/waiting/confirm-enter",
                    data={'reg_id': reg_id}
                )
        else:
            print_warning("候诊队列为空，跳过呼叫、过号、确认进入测试")
    
    # ============================================
    # 测试完成
    # ============================================
    print("\n" + "="*60)
    print("Admin API 测试完成")
    print("="*60 + "\n")
    
    print_info("提示：")
    print("  1. 确保后端服务正在运行 (python run.py)")
    print("  2. 确保数据库已初始化并有测试数据")
    print("  3. 某些测试可能因为数据不存在而失败，这是正常的")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print_error(f"测试过程中发生错误: {str(e)}")







