<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.subtitle') }}</p>
    </div>

    <div class="card budget-card">
      <div class="budget-row">
        <label for="budget-slider" class="budget-label">{{ t('restocking.budgetLabel') }}</label>
        <span class="budget-value">{{ currencySymbol }}{{ budget.toLocaleString() }}</span>
      </div>
      <input
        id="budget-slider"
        v-model.number="budget"
        type="range"
        min="0"
        max="100000"
        step="500"
        class="budget-slider"
      />
      <div class="budget-scale">
        <span>{{ currencySymbol }}0</span>
        <span>{{ currencySymbol }}100,000</span>
      </div>
    </div>

    <div v-if="error" class="error">{{ error }}</div>
    <div v-if="successMessage" class="message success-message">{{ successMessage }}</div>
    <div v-if="submitError" class="message error-message">{{ submitError }}</div>

    <div v-if="loading && !recommendations" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="recommendations">
      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ recommendations.budget.toLocaleString() }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.plannedSpend') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ recommendations.total_cost.toLocaleString() }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ recommendations.remaining.toLocaleString() }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header header-with-action">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }} ({{ items.length }})</h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="items.length === 0 || submitting"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.submitting') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="items.length === 0" class="empty-state">{{ t('restocking.emptyState') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.name') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.currentStock') }}</th>
                <th class="num">{{ t('restocking.table.forecast') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.sku">
                <td class="mono"><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>
                  <span :class="['badge', getTrendClass(item.trend)]">{{ getTrendLabel(item.trend) }}</span>
                </td>
                <td class="num">{{ item.current_stock.toLocaleString() }}</td>
                <td class="num">{{ item.forecasted_demand.toLocaleString() }}</td>
                <td class="num"><strong>{{ item.quantity.toLocaleString() }}</strong></td>
                <td class="num">{{ currencySymbol }}{{ item.unit_cost.toLocaleString() }}</td>
                <td class="num"><strong>{{ currencySymbol }}{{ item.line_total.toLocaleString() }}</strong></td>
                <td class="num">{{ t('restocking.daysUnit', { count: item.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="skipped.length > 0" class="skipped-note">
          {{ t('restocking.skippedNote', { count: skipped.length, items: skippedLabel }) }}
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const currencySymbol = computed(() => (currentCurrency.value === 'JPY' ? '¥' : '$'))

    const budget = ref(20000)
    const recommendations = ref(null)
    const loading = ref(true)
    const error = ref(null)
    const submitting = ref(false)
    const successMessage = ref('')
    const submitError = ref('')

    const items = computed(() => recommendations.value?.items || [])
    const skipped = computed(() => recommendations.value?.skipped || [])
    const skippedLabel = computed(() =>
      skipped.value.map(s => `${s.sku} (${translateProductName(s.name)})`).join(', ')
    )

    let requestId = 0
    const loadRecommendations = async () => {
      const current = ++requestId
      try {
        loading.value = true
        error.value = null
        const data = await api.getRestockRecommendations(budget.value)
        if (current === requestId) recommendations.value = data
      } catch (err) {
        if (current === requestId) {
          error.value = t('restocking.loadError') + ': ' + err.message
        }
      } finally {
        if (current === requestId) loading.value = false
      }
    }

    let debounceTimer = null
    watch(budget, () => {
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(loadRecommendations, 300)
    })

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, { year: 'numeric', month: 'short', day: 'numeric' })
    }

    const placeOrder = async () => {
      if (items.value.length === 0 || submitting.value) return
      submitting.value = true
      successMessage.value = ''
      submitError.value = ''
      try {
        const result = await api.submitRestockOrder({
          items: items.value.map(i => ({ sku: i.sku, quantity: i.quantity })),
          budget: budget.value
        })
        successMessage.value = t('restocking.successMessage', {
          orderNumber: result.order_number,
          days: result.lead_time_days,
          date: formatDate(result.expected_delivery)
        })
        await loadRecommendations()
      } catch (err) {
        const detail = err.response?.data?.detail
        submitError.value = t('restocking.errorMessage') + (typeof detail === 'string' ? ': ' + detail : '')
      } finally {
        submitting.value = false
      }
    }

    const getTrendClass = (trend) => {
      const map = { increasing: 'danger', stable: 'info', decreasing: 'success' }
      return map[trend] || 'info'
    }

    const getTrendLabel = (trend) => {
      return ['increasing', 'stable', 'decreasing'].includes(trend) ? t(`trends.${trend}`) : trend
    }

    onMounted(loadRecommendations)
    onBeforeUnmount(() => clearTimeout(debounceTimer))

    return {
      t,
      currencySymbol,
      budget,
      recommendations,
      loading,
      error,
      submitting,
      successMessage,
      submitError,
      items,
      skipped,
      skippedLabel,
      placeOrder,
      getTrendClass,
      getTrendLabel,
      translateProductName
    }
  }
}
</script>

<style scoped>
.budget-card {
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
  animation: fade-up 0.4s ease both;
}

.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.75rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-muted);
}

.budget-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 1.5rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: var(--text);
}

.budget-slider {
  width: 100%;
  accent-color: var(--accent);
  cursor: pointer;
}

.budget-slider:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--accent-ring);
  border-radius: var(--radius-sm);
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--text-subtle);
  margin-top: 0.25rem;
}

.header-with-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.place-order-btn {
  background: var(--accent);
  color: #fff;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  padding: 0.5rem 1.125rem;
  font-family: var(--font-sans);
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  box-shadow: var(--shadow-xs);
  transition: background 0.15s, box-shadow 0.15s;
}

.place-order-btn:hover:not(:disabled) {
  background: var(--accent-hover);
}

.place-order-btn:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.place-order-btn:disabled {
  background: var(--surface-muted);
  color: var(--text-subtle);
  border-color: var(--border);
  box-shadow: none;
  cursor: not-allowed;
}

.num {
  text-align: right;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

th.num {
  font-family: inherit;
}

.mono {
  font-family: var(--font-mono);
  font-size: 0.8125rem;
}

.restocking .stats-grid > * {
  animation: fade-up 0.4s ease both;
}
.restocking .stats-grid > *:nth-child(2) { animation-delay: 0.05s; }
.restocking .stats-grid > *:nth-child(3) { animation-delay: 0.1s; }

.message {
  padding: 0.75rem 1rem;
  border-radius: var(--radius);
  margin-bottom: 1rem;
  font-size: 0.875rem;
}

.success-message {
  background: var(--success-soft);
  border: 1px solid var(--success);
  color: var(--success);
}

.error-message {
  background: var(--danger-soft);
  border: 1px solid var(--danger);
  color: var(--danger);
}

.loading,
.error {
  padding: 2rem;
  text-align: center;
  color: var(--text-muted);
}
.error { color: var(--danger); }

.empty-state {
  padding: 2rem;
  text-align: center;
  color: var(--text-muted);
}

.skipped-note {
  padding: 0.75rem 1.5rem;
  border-top: 1px solid var(--border);
  font-size: 0.8125rem;
  color: var(--text-muted);
}

@keyframes fade-up {
  from { opacity: 0; transform: translateY(6px); }
  to { opacity: 1; transform: none; }
}

@media (prefers-reduced-motion: reduce) {
  .budget-card,
  .restocking .stats-grid > * { animation: none; }
}
</style>
