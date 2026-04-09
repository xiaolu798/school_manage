# 调试指南

如果页面没有显示内容，请按以下步骤检查：

## 1. 检查浏览器控制台
打开浏览器开发者工具（F12），查看 Console 标签页是否有错误信息。

## 2. 确认 Element Plus 已安装
在项目根目录运行：
```bash
npm install element-plus @element-plus/icons-vue
```

## 3. 确认开发服务器正在运行
```bash
npm run dev
```
应该看到类似输出：
```
VITE v7.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
```

## 4. 检查网络请求
在浏览器开发者工具的 Network 标签页，查看是否有资源加载失败。

## 5. 清除缓存
- 清除浏览器缓存
- 或者在浏览器中按 Ctrl+Shift+R (Windows) 或 Cmd+Shift+R (Mac) 强制刷新

## 6. 检查文件路径
确认以下文件存在：
- `src/components/home/HeaderNav.vue`
- `src/components/home/BannerSearch.vue`
- `src/components/home/ResourceCategories.vue`
- `src/components/home/LatestResources.vue`
- `src/components/home/HotResources.vue`
- `src/components/home/RecommendResources.vue`
- `src/components/home/PageFooter.vue`

## 7. 测试简单页面
访问测试页面：`http://localhost:5173/test`（如果已添加路由）
或直接修改 `src/views/HomeView.vue`，先只显示一个简单的 div 测试。

## 常见错误

### 错误：Cannot find module '@element-plus/icons-vue'
**解决**：运行 `npm install @element-plus/icons-vue`

### 错误：Cannot find module '@/components/home/...'
**解决**：检查 `vite.config.ts` 中的路径别名配置

### 白屏但无错误
**可能原因**：
1. Element Plus CSS 未加载
2. 组件渲染错误但被静默处理
3. 路由配置问题

**解决**：检查 `src/main.ts` 中是否正确导入了 `'element-plus/dist/index.css'`