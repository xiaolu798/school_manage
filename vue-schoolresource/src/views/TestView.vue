<template>
  <div style="padding: 40px; background: #f5f7fa; min-height: 100vh;">
    <h1 style="color: #303133; margin-bottom: 20px;">测试页面</h1>
    <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
      <h2>基础 HTML 测试</h2>
      <p>如果你能看到这段文字，说明 Vue 应用已正常运行</p>
    </div>
    <div style="background: white; padding: 20px; border-radius: 8px;">
      <h2>Element Plus 测试</h2>
      <el-button type="primary" style="margin-right: 10px;">主要按钮</el-button>
      <el-button type="success">成功按钮</el-button>
      <p style="margin-top: 20px; color: #909399;">
        如果上面的按钮正常显示，说明 Element Plus 已正确安装
      </p>
    </div>
    <div style="margin-top: 20px;">
      <el-link :to="{ name: 'home' }" type="primary">返回首页</el-link>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>