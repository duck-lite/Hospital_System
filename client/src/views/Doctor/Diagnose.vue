<template>
    <div class="diagnose-container">
        <el-card class="box-card">
            <template #header>
                <div class="card-header">
                    <span>AI 智能影像诊断 (SAM3 模型演示)</span>
                    <el-tag type="success" v-if="analyzed">分析完成</el-tag>
                    <el-tag type="info" v-else>待分析</el-tag>
                </div>
            </template>

            <div class="content-area">
                <div class="control-panel">
                    <el-upload class="upload-demo" drag action="#" :auto-upload="false" :on-change="handleFileChange"
                        multiple>
                        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                        <div class="el-upload__text">
                            拖拽影像文件到此处 或 <em>点击上传</em>
                        </div>
                        <template #tip>
                            <div class="el-upload__tip">
                                支持 DICOM/JPG/PNG 文件
                            </div>
                        </template>
                    </el-upload>

                    <el-divider />

                    <div class="patient-info">
                        <p><strong>当前患者：</strong>{{ patientName }} (ID: {{ patientId }})</p>
                        <p><strong>影像类型：</strong>{{ imageType }}</p>
                    </div>

                    <el-button type="primary" size="large" :loading="loading" @click="startDiagnosis" class="start-btn">
                        {{ loading ? 'AI 正在推理中...' : '开始 AI 诊断' }}
                    </el-button>
                </div>

                <div class="image-viewer">
                    <div class="viewport" v-if="imageUrl">
                        <img :src="imageUrl" class="raw-image" alt="Original CT" />

                        <transition name="fade">
                            <div v-show="showMask" class="ai-mask-layer">
                                <div class="mock-mask-overlay"></div>
                            </div>
                        </transition>
                    </div>
                    <el-empty v-else description="请先上传影像" />
                </div>
            </div>
        </el-card>
    </div>
</template>
  
<script setup>
import { computed, ref, watchEffect } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useRoute } from 'vue-router'

const route = useRoute()

const STORAGE_KEY = 'doctor_current_patient'

const patientName = computed(() => {
    const v = route.query.patientName
    return typeof v === 'string' && v.trim() ? v : '张三'
})

const patientId = computed(() => {
    const v = route.query.patientId
    return typeof v === 'string' && v.trim() ? v : 'P-2026001'
})

const imageType = computed(() => {
    const v = route.query.imageType
    return typeof v === 'string' && v.trim() ? v : '胸部 CT'
})

watchEffect(() => {
    const recordId = route.query.recordId
    const patientIdQ = route.query.patientId
    const patientNameQ = route.query.patientName
    const imageTypeQ = route.query.imageType

    if (typeof recordId !== 'string' || !recordId.trim()) return

    try {
        localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify({
                recordId: recordId,
                patientId: typeof patientIdQ === 'string' ? patientIdQ : '',
                patientName: typeof patientNameQ === 'string' ? patientNameQ : '',
                imageType: typeof imageTypeQ === 'string' ? imageTypeQ : ''
            })
        )
    } catch (e) {
    }
})

// 状态定义
const loading = ref(false)     // 是否正在分析
const analyzed = ref(false)    // 是否分析完成
const showMask = ref(false)    // 是否显示红层
const imageUrl = ref('')       // 原图预览地址

// 1. 模拟上传：用户选图后，直接在本地显示，不发请求
const handleFileChange = (uploadFile) => {
    // 创建一个本地 URL 用于预览
    imageUrl.value = URL.createObjectURL(uploadFile.raw)
    // 重置状态
    analyzed.value = false
    showMask.value = false
}

// 2. 模拟 AI 诊断 (Vibe Coding 核心)
const startDiagnosis = () => {
    if (!imageUrl.value) {
        ElMessage.warning('请先选择一张图片')
        return
    }

    loading.value = true
    analyzed.value = false
    showMask.value = false

    // 假装后端在跑 Python 模型 (延迟 2 秒)
    setTimeout(() => {
        loading.value = false
        analyzed.value = true
        showMask.value = true // 开启图层
        ElMessage.success('AI 分析完成，置信度 0.98')
    }, 2000)
}
</script>
  
<style scoped>
.diagnose-container {
    padding: 20px;
}

.content-area {
    display: flex;
    gap: 20px;
    height: 600px;
}

.control-panel {
    width: 300px;
    border-right: 1px solid #eee;
    padding-right: 20px;
}

.image-viewer {
    flex: 1;
    background-color: #000;
    /* 阅片一般是黑底 */
    display: flex;
    justify-content: center;
    align-items: center;
    border-radius: 4px;
    overflow: hidden;
    position: relative;
}

.viewport {
    position: relative;
    /* 关键：作为定位基准 */
    display: inline-block;
}

.raw-image {
    max-width: 100%;
    max-height: 550px;
    display: block;
}

.ai-mask-layer {
    position: absolute;
    /* 绝对定位，覆盖在原图上 */
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    /* 让鼠标穿透，不影响底下操作 */

    /* 如果没有mask图片，这里模拟一个中间红圈 */
    display: flex;
    justify-content: center;
    align-items: center;
}

.mock-mask-overlay {
    width: 30%;
    height: 30%;
    background-color: rgba(255, 0, 0, 0.4);
    /* 半透明红色 */
    border: 2px solid red;
    border-radius: 50%;
    box-shadow: 0 0 20px red;
}

/* 动画效果 */
.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.5s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}

.start-btn {
    width: 100%;
    margin-top: 20px;
}
</style>    
