# 修改日志 - 排队叫号逻辑优化

## 修改时间
2026-01-21

## 修改内容

### 问题1：医生无法重复呼叫患者

**问题描述：**
原先的逻辑中，医生只能呼叫状态为"已进入"的患者，如果患者已经是"正在呼叫"状态，医生无法再次呼叫。这在实际使用中不够灵活。

**修改方案：**
允许医生重复呼叫患者，即使患者已经是"正在呼叫"状态。

### 问题3：患者端显示的当前叫号不准确

**问题描述：**
患者端显示的"当前叫号"是硬编码的 `A001`，即使该号码的患者已经完成就诊，新挂号的患者仍然看到"当前叫号: A001"。这导致患者无法准确了解候诊进度。

**修改方案：**
1. 创建后端API，动态获取候诊室的当前叫号（状态为"正在呼叫"的最新记录）
2. 修改前端代码，从后端实时获取当前叫号信息
3. 添加定时刷新机制，每10秒更新一次当前叫号

**问题描述：**
医生完成接诊并提交病历后，`triage_record` 表中的记录仍然保留，`call_status` 显示为"正在呼叫"。这会导致数据冗余，且不符合业务逻辑。

**修改方案：**
当医生提交病历完成接诊后，删除 `triage_record` 表中的对应记录。

### 代码修改

#### 1. 修改 `server/app/blueprints/doctor.py` - 允许重复呼叫

**修改前：**
```python
if triage.call_status != '已进入':
    return jsonify({'error': 'Patient has not entered consultation area'}), 409
```

**修改后：**
```python
# 允许从"已进入"或"正在呼叫"状态都可以呼叫（移除状态检查）
# 更新 TriageRecord 状态为"正在呼叫"
triage.call_status = '正在呼叫'
triage.triage_time = datetime.datetime.now()
```

#### 3. 新增 `server/app/blueprints/patient.py` - 获取当前叫号API

**新增接口：**
```python
@patient_bp.route('/waiting-room/<int:waiting_room_id>/current-calling', methods=['GET'])
def get_current_calling(waiting_room_id):
    """
    获取指定候诊室的当前叫号信息
    返回：当前正在呼叫的号码、候诊人数等
    """
    # 查询该候诊室中状态为"就诊中"且call_status为"正在呼叫"的最新记录
    current_calling = db.session.query(
        Registration.queue_number,
        TriageRecord.triage_time
    ).join(
        TriageRecord,
        and_(
            Registration.patient_id == TriageRecord.patient_id,
            Registration.waiting_room_id == TriageRecord.waiting_room_id
        )
    ).filter(
        Registration.waiting_room_id == waiting_room_id,
        Registration.status == '就诊中',
        TriageRecord.call_status == '正在呼叫'
    ).order_by(
        TriageRecord.triage_time.desc()
    ).first()
    
    # 统计候诊人数
    waiting_count = Registration.query.filter(
        Registration.waiting_room_id == waiting_room_id,
        Registration.status.in_(['待诊', '就诊中'])
    ).count()
    
    return jsonify({
        'current_calling': current_calling[0] if current_calling else None,
        'waiting_count': waiting_count
    })
```

#### 4. 修改 `client/src/api/patient.js` - 添加前端API

**新增函数：**
```javascript
export const getCurrentCalling = (waitingRoomId) => {
  return axios.get(`${API_BASE_URL}/waiting-room/${waitingRoomId}/current-calling`)
}
```

#### 5. 修改 `client/src/views/Patient/PatientHome.vue` - 动态获取当前叫号

**主要修改：**
1. 添加 `fetchCurrentCalling()` 函数，从后端获取当前叫号
2. 在挂号成功后调用该函数
3. 在页面加载时调用该函数
4. 添加定时器，每10秒刷新一次当前叫号

**代码片段：**
```javascript
// 获取当前叫号信息
const fetchCurrentCalling = async () => {
  if (!currentReg.waitingRoomId) return
  
  try {
    const response = await getCurrentCalling(currentReg.waitingRoomId)
    if (response.data) {
      currentReg.callingNumber = response.data.current_calling || '暂无'
      
      // 计算剩余等待人数
      if (currentReg.myNumber && response.data.current_calling) {
        const myNum = parseInt(currentReg.myNumber.replace(/\D/g, ''))
        const callingNum = parseInt(response.data.current_calling.replace(/\D/g, ''))
        currentReg.remaining = Math.max(0, myNum - callingNum)
      } else {
        currentReg.remaining = response.data.waiting_count || 0
      }
    }
  } catch (error) {
    console.error('获取当前叫号失败:', error)
    currentReg.callingNumber = '暂无'
    currentReg.remaining = 0
  }
}

// 定时刷新（每10秒）
setInterval(() => {
  if (currentReg.waitingRoomId) {
    fetchCurrentCalling()
  }
}, 10000)
```

**修改前：**
```python
# 2. 更新挂号单状态为 '已完成'
reg = Registration.query.get(reg_id)
if reg:
    reg.status = '已完成'
    
# 3. 更新 TriageRecord 状态（保持"正在呼叫"状态）
# 已完成的状态通过 registration.status = '已完成' 来体现

db.session.commit()
```

**修改后：**
```python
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
```

### 新的业务流程

1. **患者挂号** → `status = '待诊'`
2. **管理员呼叫** → `status = '就诊中'`, `call_status = '已进入'`
3. **医生呼叫** → `status = '就诊中'`, `call_status = '正在呼叫'`（可重复呼叫）
4. **医生接诊** → `status = '已完成'`

### 优点

1. **更灵活**：医生可以多次呼叫患者，适应实际场景（患者未听到、患者暂时离开等）
2. **更简单**：减少了状态检查的复杂度
3. **更实用**：符合医院实际工作流程
4. **数据清洁**：接诊完成后自动清理 `triage_record` 表，避免数据冗余
5. **逻辑清晰**：`triage_record` 只保存正在候诊的记录，已完成的通过 `registration.status` 体现
6. **实时准确**：患者端能够实时看到准确的当前叫号，避免误导
7. **自动更新**：每10秒自动刷新叫号信息，无需手动刷新页面

### 测试建议

1. 测试管理员呼叫后，医生能否看到患者（状态为"已进入"）
2. 测试医生首次呼叫，状态是否变为"正在呼叫"
3. 测试医生重复呼叫，是否能成功（不报错）
4. 测试医生接诊后，患者是否从队列中消失
5. **测试患者端当前叫号显示是否准确**
6. **测试A001完成后，A002患者看到的当前叫号是否更新**
7. **测试定时刷新功能，等待10秒后叫号是否自动更新**

### 相关文件

- `server/app/blueprints/doctor.py` - 医生呼叫逻辑
- `QUEUE_WORKFLOW.md` - 流程说明文档
- `TESTING_GUIDE.md` - 测试指南

### 数据库状态说明

| 阶段 | registration.status | triage_record.call_status | triage_record存在 | 医生端显示 |
|------|---------------------|---------------------------|------------------|-----------|
| 患者挂号 | 待诊 | - | ❌ 否 | 不显示 |
| 管理员呼叫 | 就诊中 | 已进入 | ✅ 是 | 显示（绿色） |
| 医生呼叫 | 就诊中 | 正在呼叫 | ✅ 是 | 显示（橙色） |
| 医生再次呼叫 | 就诊中 | 正在呼叫 | ✅ 是 | 显示（橙色） |
| 医生接诊完成 | 已完成 | - | ❌ 否（已删除） | 不显示 |

### 注意事项

- `registration.status = '就诊中'` 是医生端查询的关键过滤条件
- 只有管理员呼叫后，患者才会出现在医生端
- 医生可以对同一患者多次呼叫，每次呼叫都会更新 `triage_time`
- 患者完成就诊后，`registration.status` 变为 `'已完成'`，从医生端队列中消失
- **重要**：接诊完成后会删除 `triage_record` 记录，保持数据表清洁
- `triage_record` 表只保存当前正在候诊的患者，历史记录通过 `registration` 表查询

