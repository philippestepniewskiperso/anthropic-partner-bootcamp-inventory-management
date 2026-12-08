<template>
  <div class="app" :class="{ 'is-collapsed': collapsed, 'drawer-open': mobileOpen }">
    <div class="sidebar-backdrop" @click="mobileOpen = false"></div>
    <aside class="sidebar" id="app-sidebar">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9L12 3z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/></svg>
        </div>
        <div class="brand-text">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-sub">{{ t('nav.subtitle') }}</span>
        </div>
      </div>

      <nav class="nav-links">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-link"
          :class="{ active: $route.path === item.to }"
          :title="collapsed ? t(item.label) : undefined"
        >
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <template v-if="item.icon === 'overview'">
              <rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/>
            </template>
            <template v-else-if="item.icon === 'inventory'">
              <path d="M3.5 7.5L12 3l8.5 4.5v9L12 21l-8.5-4.5v-9z"/><path d="M3.5 7.5L12 12l8.5-4.5M12 12v9"/>
            </template>
            <template v-else-if="item.icon === 'orders'">
              <rect x="5" y="4.5" width="14" height="16.5" rx="2"/><path d="M9 4.5V3.5h6v1M8.5 11h7M8.5 15h5"/>
            </template>
            <template v-else-if="item.icon === 'finance'">
              <path d="M4 7.5A2.5 2.5 0 016.5 5H18a1.5 1.5 0 011.5 1.5V9"/><path d="M4 7.5v10A2.5 2.5 0 006.5 20H19a1.5 1.5 0 001.5-1.5v-8A1.5 1.5 0 0019 9H6.5A2.5 2.5 0 014 6.5"/><circle cx="16.5" cy="14.5" r="1"/>
            </template>
            <template v-else-if="item.icon === 'demand'">
              <path d="M3.5 3.5v17h17"/><path d="M7 15l4-4.5 3 3L20 7"/><path d="M15.5 7H20v4.5"/>
            </template>
            <template v-else-if="item.icon === 'restocking'">
              <path d="M2.5 6.5h11v9h-11z"/><path d="M13.5 9.5h4l3 3.5v2.5h-7"/><circle cx="6.5" cy="17.5" r="1.75"/><circle cx="17" cy="17.5" r="1.75"/>
            </template>
            <template v-else>
              <path d="M6 3.5h8l4.5 4.5v12a1 1 0 01-1 1H6a1 1 0 01-1-1v-16a1 1 0 011-1z"/><path d="M14 3.5V8h4.5M8.5 17v-3M12 17v-5.5M15.5 17v-2"/>
            </template>
          </svg>
          <span class="nav-label">{{ t(item.label) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <LanguageSwitcher :compact="collapsed" />
        <ProfileMenu
          :compact="collapsed"
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
        <button
          class="collapse-btn"
          type="button"
          :title="collapsed ? t('nav.expand') : t('nav.collapse')"
          :aria-label="collapsed ? t('nav.expand') : t('nav.collapse')"
          @click="toggleCollapsed"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M9.5 4.5v15"/>
            <path :d="collapsed ? 'M13.5 10l2 2-2 2' : 'M15.5 10l-2 2 2 2'"/>
          </svg>
          <span class="nav-label">{{ t('nav.collapse') }}</span>
        </button>
      </div>
    </aside>

    <div class="main-area">
      <header class="topbar">
        <button
          class="hamburger"
          type="button"
          :aria-label="t('nav.menu')"
          aria-controls="app-sidebar"
          :aria-expanded="mobileOpen"
          @click="mobileOpen = !mobileOpen"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
        </button>
        <h1 class="topbar-title">{{ pageTitle }}</h1>
        <FilterBar />
      </header>
      <main class="main-content">
        <router-view v-slot="{ Component, route }">
          <transition name="page" mode="out-in">
            <component :is="Component" :key="route.path" />
          </transition>
        </router-view>
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()

    const navItems = [
      { to: '/', label: 'nav.overview', icon: 'overview' },
      { to: '/inventory', label: 'nav.inventory', icon: 'inventory' },
      { to: '/orders', label: 'nav.orders', icon: 'orders' },
      { to: '/spending', label: 'nav.finance', icon: 'finance' },
      { to: '/demand', label: 'nav.demandForecast', icon: 'demand' },
      { to: '/restocking', label: 'nav.restocking', icon: 'restocking' },
      { to: '/reports', label: 'nav.reports', icon: 'reports' }
    ]

    const pageTitle = computed(() => {
      const item = navItems.find(i => i.to === route.path)
      return item ? t(item.label) : t('nav.companyName')
    })

    const readCollapsed = () => {
      try {
        return localStorage.getItem('sidebarCollapsed') === 'true'
      } catch (e) {
        return false
      }
    }
    const collapsed = ref(readCollapsed())
    const mobileOpen = ref(false)

    const toggleCollapsed = () => {
      collapsed.value = !collapsed.value
      try {
        localStorage.setItem('sidebarCollapsed', String(collapsed.value))
      } catch (e) {
        // storage unavailable
      }
    }

    watch(() => route.path, () => {
      mobileOpen.value = false
    })
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      navItems,
      pageTitle,
      collapsed,
      mobileOpen,
      toggleCollapsed,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
:root {
  --font-sans: 'Hanken Grotesk', ui-sans-serif, sans-serif;
  --font-mono: 'IBM Plex Mono', ui-monospace, monospace;
  --bg: #f7f8fa; --surface: #ffffff; --surface-muted: #f1f3f7;
  --border: #e4e7ec; --border-strong: #d0d5dd;
  --text: #0f172a; --text-muted: #64748b; --text-subtle: #94a3b8;
  --accent: #4f46e5; --accent-hover: #4338ca; --accent-soft: #eef2ff; --accent-ring: rgba(79,70,229,.18);
  --success: #059669; --success-soft: #ecfdf5; --warning: #d97706; --warning-soft: #fffbeb; --danger: #dc2626; --danger-soft: #fef2f2; --info: #2563eb; --info-soft: #eff6ff;
  --sidebar-bg: #0f172a; --sidebar-text: #94a3b8; --sidebar-text-active: #ffffff; --sidebar-hover: rgba(255,255,255,.06); --sidebar-active: rgba(99,102,241,.18);
  --radius-sm: 6px; --radius: 10px; --radius-lg: 14px;
  --shadow-xs: 0 1px 2px rgba(16,24,40,.05);
  --shadow-sm: 0 1px 3px rgba(16,24,40,.06), 0 1px 2px rgba(16,24,40,.04);
  --shadow-md: 0 8px 24px -6px rgba(16,24,40,.10), 0 2px 6px rgba(16,24,40,.05);
  --sidebar-width: 248px; --sidebar-collapsed: 72px;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  background: var(--bg);
  color: var(--text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ---------- Shell ---------- */
.app {
  --sb-w: var(--sidebar-width);
  min-height: 100vh;
}

.app.is-collapsed {
  --sb-w: var(--sidebar-collapsed);
}

.sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  width: var(--sb-w);
  background: var(--sidebar-bg);
  color: var(--sidebar-text);
  display: flex;
  flex-direction: column;
  z-index: 200;
  transition: width 0.22s ease, transform 0.22s ease;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  height: 64px;
  padding: 0 20px;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(79, 70, 229, 0.45);
}

.brand-mark svg {
  width: 18px;
  height: 18px;
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.25;
}

.brand-name {
  color: #fff;
  font-weight: 600;
  font-size: 15px;
  letter-spacing: -0.01em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-sub {
  font-size: 11.5px;
  color: var(--sidebar-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nav-links {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 16px 12px;
  overflow-y: auto;
  overflow-x: hidden;
}

.nav-link,
.collapse-btn {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  height: 40px;
  padding: 0 12px;
  border-radius: var(--radius-sm);
  color: var(--sidebar-text);
  text-decoration: none;
  font-family: inherit;
  font-size: 14px;
  font-weight: 500;
  white-space: nowrap;
  background: none;
  border: none;
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.nav-link:hover,
.collapse-btn:hover {
  background: var(--sidebar-hover);
  color: #e2e8f0;
}

.nav-link.active {
  background: var(--sidebar-active);
  color: var(--sidebar-text-active);
}

.nav-link.active::before {
  content: '';
  position: absolute;
  left: -12px;
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: #6366f1;
}

.nav-link:focus-visible,
.collapse-btn:focus-visible,
.hamburger:focus-visible {
  outline: 2px solid #818cf8;
  outline-offset: 1px;
}

.nav-icon,
.collapse-btn svg {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  flex-shrink: 0;
}

.main-area {
  margin-left: var(--sb-w);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  transition: margin-left 0.22s ease;
  min-width: 0;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  gap: 16px;
  min-height: 64px;
  padding: 10px 32px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

.topbar-title {
  font-size: 15px;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: var(--text);
  white-space: nowrap;
  margin-right: auto;
}

.hamburger {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.hamburger svg {
  width: 20px;
  height: 20px;
}

.sidebar-backdrop {
  display: none;
}

.main-content {
  flex: 1;
  width: 100%;
  max-width: 1440px;
  margin: 0 auto;
  padding: 32px;
}

/* Collapsed (desktop only) */
@media (min-width: 901px) {
  .is-collapsed .brand {
    padding: 0;
    justify-content: center;
  }
  .is-collapsed .brand-text,
  .is-collapsed .nav-label {
    display: none;
  }
  .is-collapsed .nav-link,
  .is-collapsed .collapse-btn {
    justify-content: center;
    padding: 0;
  }
  .is-collapsed .nav-link.active::before {
    left: -12px;
  }
}

/* Mobile drawer */
@media (max-width: 900px) {
  .sidebar {
    width: var(--sidebar-width);
    transform: translateX(-100%);
  }
  .drawer-open .sidebar {
    transform: translateX(0);
    box-shadow: 8px 0 32px rgba(15, 23, 42, 0.35);
  }
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    z-index: 150;
    background: rgba(15, 23, 42, 0.45);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.2s ease;
  }
  .drawer-open .sidebar-backdrop {
    opacity: 1;
    pointer-events: auto;
  }
  .collapse-btn {
    display: none;
  }
  .main-area {
    margin-left: 0;
  }
  .hamburger {
    display: inline-flex;
  }
  .topbar {
    flex-wrap: wrap;
    padding: 10px 16px;
  }
  .main-content {
    padding: 20px 16px;
  }
}

/* Route transition */
.page-enter-active,
.page-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.page-enter-from {
  opacity: 0;
  transform: translateY(6px);
}
.page-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .sidebar,
  .main-area,
  .page-enter-active,
  .page-leave-active,
  .stat-card,
  .nav-link {
    transition: none !important;
  }
  .page-enter-from {
    transform: none;
  }
}

/* ---------- Shared components ---------- */
.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 4px;
  letter-spacing: -0.02em;
  line-height: 1.25;
}

.page-header p {
  color: var(--text-muted);
  font-size: 14px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--surface);
  padding: 20px;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-xs);
  transition: box-shadow 0.2s ease, transform 0.2s ease, border-color 0.2s ease;
}

.stat-card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.stat-label {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 10px;
}

.stat-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 28px;
  font-weight: 500;
  color: var(--text);
  letter-spacing: -0.02em;
  line-height: 1.15;
}

.stat-card.warning .stat-value { color: var(--warning); }
.stat-card.success .stat-value { color: var(--success); }
.stat-card.danger .stat-value { color: var(--danger); }
.stat-card.info .stat-value { color: var(--info); }

.card {
  background: var(--surface);
  border-radius: var(--radius-lg);
  padding: 20px;
  border: 1px solid var(--border);
  box-shadow: var(--shadow-xs);
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border);
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.01em;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
}

thead {
  background: var(--surface-muted);
}

th {
  text-align: left;
  padding: 10px 12px;
  font-weight: 600;
  color: var(--text-muted);
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: var(--surface-muted);
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

th:first-child { border-top-left-radius: var(--radius-sm); }
th:last-child { border-top-right-radius: var(--radius-sm); }

td {
  padding: 12px;
  border-top: 1px solid var(--border);
  color: var(--text);
  font-size: 14px;
}

tbody tr:first-child td {
  border-top: none;
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: var(--surface-muted);
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.4;
  letter-spacing: 0.01em;
  white-space: nowrap;
}

.badge.success,
.badge.increasing { background: var(--success-soft); color: #047857; }

.badge.warning,
.badge.medium { background: var(--warning-soft); color: #b45309; }

.badge.danger,
.badge.decreasing,
.badge.high { background: var(--danger-soft); color: #b91c1c; }

.badge.info,
.badge.low { background: var(--info-soft); color: #1d4ed8; }

.badge.stable { background: var(--accent-soft); color: var(--accent-hover); }

.loading {
  text-align: center;
  padding: 48px;
  color: var(--text-muted);
  font-size: 14px;
}

.error {
  background: var(--danger-soft);
  border: 1px solid #fecaca;
  color: #b91c1c;
  padding: 14px 16px;
  border-radius: var(--radius);
  margin: 16px 0;
  font-size: 14px;
}
</style>
