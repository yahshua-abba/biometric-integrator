/**
 * Toast notification composable
 */

import { ref } from 'vue'

const toasts = ref([])
let toastId = 0

export function useToast() {
  const addToast = (message, type = 'info', duration = 5000) => {
    // The same message is already on screen: keep that one instead of stacking a copy
    const existing = toasts.value.find(t => t.message === message && t.type === type)
    if (existing) {
      if (existing.timer) clearTimeout(existing.timer)
      if (duration > 0) {
        existing.timer = setTimeout(() => removeToast(existing.id), duration)
      }
      return existing.id
    }

    const id = toastId++
    const toast = {
      id,
      message,
      type, // 'success', 'error', 'warning', 'info'
      duration
    }

    if (duration > 0) {
      toast.timer = setTimeout(() => {
        removeToast(id)
      }, duration)
    }

    toasts.value.push(toast)

    return id
  }

  const removeToast = (id) => {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index > -1) {
      toasts.value.splice(index, 1)
    }
  }

  const success = (message, duration) => addToast(message, 'success', duration)
  const error = (message, duration) => addToast(message, 'error', duration)
  const warning = (message, duration) => addToast(message, 'warning', duration)
  const info = (message, duration) => addToast(message, 'info', duration)

  return {
    toasts,
    addToast,
    removeToast,
    success,
    error,
    warning,
    info
  }
}
