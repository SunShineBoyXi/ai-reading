#!/usr/bin/env python3
"""批量操作接口测试脚本"""
import requests
import json

BASE_URL = "http://localhost:8080"

# 测试用的 token（需要先登录获取）
TOKEN = ""

def login():
    """登录获取 token"""
    global TOKEN
    response = requests.post(
        f"{BASE_URL}/srms/user/login",
        json={"username": "admin", "password": "admin123"}
    )
    if response.status_code == 200:
        data = response.json()
        TOKEN = data.get("access_token")
        print(f"✓ 登录成功，获取 token")
        return True
    else:
        print(f"✗ 登录失败: {response.text}")
        return False


def test_batch_delete_students():
    """测试批量删除学生"""
    print("\n=== 测试批量删除学生 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # 测试删除不存在的学生
    response = requests.post(
        f"{BASE_URL}/srms/student/batch-delete",
        headers=headers,
        json={"ids": [99999, 99998]}
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_batch_assign_class():
    """测试批量分配班级"""
    print("\n=== 测试批量分配班级 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # 先查询现有学生
    response = requests.post(
        f"{BASE_URL}/srms/student/search",
        headers=headers,
        json={"keyword": "", "page": 1, "page_size": 5}
    )
    
    if response.status_code == 200:
        students = response.json().get("items", [])
        if students:
            student_ids = [s["id"] for s in students[:2]]
            print(f"选择学生 ID: {student_ids}")
            
            # 批量分配班级
            response = requests.post(
                f"{BASE_URL}/srms/student/batch-assign-class",
                headers=headers,
                json={
                    "ids": student_ids,
                    "grade": "三年级",
                    "class_name": "5班"
                }
            )
            print(f"状态码: {response.status_code}")
            print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        else:
            print("没有找到学生数据")


def test_batch_toggle_status():
    """测试批量启用/禁用"""
    print("\n=== 测试批量启用/禁用 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    response = requests.post(
        f"{BASE_URL}/srms/student/batch-toggle-status",
        headers=headers,
        json={"ids": [1, 2], "is_active": True}
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_batch_reset_password():
    """测试批量重置密码"""
    print("\n=== 测试批量重置密码 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    response = requests.post(
        f"{BASE_URL}/srms/student/batch-reset-password",
        headers=headers,
        json={"ids": [1, 2], "new_password": "123456"}
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_batch_delete_tasks():
    """测试批量删除任务"""
    print("\n=== 测试批量删除任务 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    response = requests.post(
        f"{BASE_URL}/api/reading-tasks/batch-delete",
        headers=headers,
        json={"task_ids": [99999]}
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_batch_assign_tasks():
    """测试批量分配任务"""
    print("\n=== 测试批量分配任务 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # 先获取任务列表
    response = requests.get(
        f"{BASE_URL}/api/reading-tasks?page=1&page_size=5",
        headers=headers
    )
    
    if response.status_code == 200:
        tasks = response.json().get("items", [])
        if tasks:
            task_ids = [t["id"] for t in tasks[:1]]
            print(f"选择任务 ID: {task_ids}")
            
            # 获取学生列表
            response = requests.post(
                f"{BASE_URL}/srms/student/search",
                headers=headers,
                json={"keyword": "", "page": 1, "page_size": 5}
            )
            
            if response.status_code == 200:
                students = response.json().get("items", [])
                if students:
                    student_ids = [s["id"] for s in students[:2]]
                    print(f"选择学生 ID: {student_ids}")
                    
                    # 批量分配任务
                    response = requests.post(
                        f"{BASE_URL}/api/reading-tasks/batch-assign",
                        headers=headers,
                        json={
                            "task_ids": task_ids,
                            "student_ids": student_ids
                        }
                    )
                    print(f"状态码: {response.status_code}")
                    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_batch_update_deadline():
    """测试批量更新截止时间"""
    print("\n=== 测试批量更新截止时间 ===")
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # 先获取任务列表
    response = requests.get(
        f"{BASE_URL}/api/reading-tasks?page=1&page_size=5",
        headers=headers
    )
    
    if response.status_code == 200:
        tasks = response.json().get("items", [])
        if tasks:
            task_ids = [t["id"] for t in tasks[:2]]
            print(f"选择任务 ID: {task_ids}")
            
            # 批量更新截止时间
            response = requests.post(
                f"{BASE_URL}/api/reading-tasks/batch-update-deadline",
                headers=headers,
                json={
                    "task_ids": task_ids,
                    "deadline": "2024-12-31T23:59:59"
                }
            )
            print(f"状态码: {response.status_code}")
            print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


if __name__ == "__main__":
    print("批量操作接口测试")
    print("=" * 60)
    
    if not login():
        print("登录失败，退出测试")
        exit(1)
    
    # 学生批量操作测试
    test_batch_delete_students()
    test_batch_assign_class()
    test_batch_toggle_status()
    test_batch_reset_password()
    
    # 任务批量操作测试
    test_batch_delete_tasks()
    test_batch_assign_tasks()
    test_batch_update_deadline()
    
    print("\n" + "=" * 60)
    print("测试完成")
