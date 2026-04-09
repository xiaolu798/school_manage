import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior() {
    // 始终滚动到顶部
    return { top: 0 }
  },
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
      meta: {
        title: '��ҳ - У԰��Դ����ϵͳ',
      },
    },
    {
      path: '/test',
      name: 'test',
      component: () => import('../views/TestView.vue'),
      meta: {
        title: '����ҳ��',
        requiresAuth: false,
      },
    },
    {
      path: '/resource-center',
      name: 'resource-center',
      component: () => import('../views/ResourceCenterView.vue'),
      meta: {
        title: '��Դ���� - У԰��Դ����ϵͳ',
      },
    },
    {
      path: '/resources/:id',
      name: 'resource-detail',
      component: () => import('../views/ResourceDetailView.vue'),
      meta: {
        title: '��Դ���� - У԰��Դ����ϵͳ',
      },
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('../views/AboutView.vue'),
      meta: {
        title: '��������',
      },
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: {
        title: '��¼ - У԰��Դ����ϵͳ',
      },
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
      meta: {
        title: 'ע�� - У԰��Դ����ϵͳ',
      },
    },
    {
      path: '/my-borrows',
      name: 'my-borrows',
      component: () => import('../views/MyBorrowsView.vue'),
      meta: {
        title: '我的借阅 - 校园资源共享系统',
        requiresAuth: true,
      },
    },
    {
      path: '/upload',
      name: 'upload-resource',
      component: () => import('../views/UploadView.vue'),
      meta: {
        title: '上传资源 - 校园资源共享系统',
        requiresAuth: true,
      },
    },
    {
      path: '/profile',
      name: 'user-profile',
      component: () => import('../views/UserCenterView.vue'),
      meta: {
        title: '个人中心 - 校园资源共享系统',
        requiresAuth: true,
      },
    },
    {
      path: '/notification',
      name: 'notification',
      component: () => import('../views/NotificationList.vue'),
      meta: {
        title: '消息通知 - 校园资源共享系统',
        requiresAuth: true,
      },
    },
  ],
})

router.afterEach((to) => {
  document.title = (to.meta.title as string) || 'У԰��Դ����ϵͳ'
})

export default router
