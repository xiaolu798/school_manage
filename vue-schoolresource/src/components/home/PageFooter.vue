<template>
  <el-footer class="page-footer" height="auto">
    <div class="footer-content">
      <div class="footer-links">
        <el-link type="info" :underline="false" class="footer-link">
          关于我们
        </el-link>
        <el-divider direction="vertical" />
        <el-link type="info" :underline="false" class="footer-link">
          使用条款
        </el-link>
        <el-divider direction="vertical" />
        <el-link type="info" :underline="false" class="footer-link">
          隐私政策
        </el-link>
        <el-divider direction="vertical" />
        <el-link type="info" :underline="false" class="footer-link">
          联系我们
        </el-link>
      </div>

      <div class="footer-info">
        <p class="copyright">
          © 2026 校园资源共享系统 - 版权所有
        </p>
        <p class="filing-number">
          备案号：待备案
        </p>
      </div>
    </div>
  </el-footer>
</template>

<script setup lang="ts">
// Footer 组件，无需逻辑
</script>

<style scoped>
.page-footer {
  background-color: #f5f7fa;
  padding: 32px 24px;
  margin-top: 40px;
}

.footer-content {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.footer-links {
  display: flex;
  align-items: center;
  gap: 8px;
}

.footer-link {
  font-size: 14px;
  color: #606266;
  transition: color 0.3s;
}

.footer-link:hover {
  color: #409eff;
}

.footer-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.copyright {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.filing-number {
  font-size: 12px;
  color: #c0c4cc;
  margin: 0;
}

@media (max-width: 768px) {
  .footer-links {
    flex-wrap: wrap;
    justify-content: center;
  }

  .footer-link {
    font-size: 12px;
  }
}
</style>