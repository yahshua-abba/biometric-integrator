<template>
  <div class="p-6 space-y-6">
    <h1 class="text-3xl font-bold text-gray-900">Configuration</h1>

    <!-- Push Configuration (Payroll API) - First -->
    <div class="card">
      <h2 class="text-xl font-semibold mb-4 flex items-center gap-2">
        <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
        </svg>
        Push Configuration
      </h2>

      <div class="space-y-4">
        <!-- API URL -->
        <div>
          <label class="label">API URL</label>
          <input
            v-model="form.push_url"
            type="url"
            placeholder="https://yahshuapayroll.com/api"
            class="input"
          />
          <p class="text-sm text-gray-500 mt-1">
            Payroll API endpoint. Change only if directed by your administrator.
          </p>
        </div>

        <!-- Logged In State -->
        <div v-if="pushLoggedIn">
          <div class="bg-green-50 border border-green-200 rounded-lg p-4">
            <div class="flex items-center gap-2 mb-2">
              <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span class="font-semibold text-green-800">Connected to Payroll System</span>
            </div>
            <p class="text-green-800">
              Logged in as <strong>{{ pushUserLogged }}</strong><br/>
              <span class="text-sm">({{ form.push_username }})</span>
            </p>
            <p class="text-sm text-green-600 mt-2">
              Last login: {{ pushTokenCreatedAt }}
            </p>
          </div>

          <div class="mt-4">
            <label class="label">Sync Interval (minutes)</label>
            <input
              v-model.number="form.push_interval_minutes"
              type="number"
              min="1"
              max="1440"
              class="input"
            />
            <p class="text-sm text-gray-500 mt-1">
              How often to automatically push data (0 to disable automatic sync)
            </p>
          </div>

          <button
            @click="logoutPush"
            :disabled="loggingOut"
            class="btn btn-secondary mt-4"
          >
            <span v-if="!loggingOut">Logout</span>
            <span v-else>Logging out...</span>
          </button>
        </div>

        <!-- Logged Out State -->
        <div v-else>
          <div class="bg-gray-50 border border-gray-200 rounded-lg p-4 mb-4">
            <p class="text-sm text-gray-600">
              <strong>Payroll API</strong><br/>
              Login to connect and sync timesheet data.
            </p>
          </div>

          <div>
            <label class="label">Email / Username</label>
            <input
              v-model="form.push_username"
              type="email"
              placeholder="timekeeping@company.com"
              class="input"
            />
          </div>

          <div>
            <label class="label">Password</label>
            <input
              v-model="form.push_password"
              type="password"
              placeholder="Enter password"
              class="input"
            />
          </div>

          <button
            @click="loginPush"
            :disabled="!form.push_username || !form.push_password || loggingIn"
            class="btn btn-primary mt-4"
          >
            <span v-if="!loggingIn">Login</span>
            <span v-else>Logging in...</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Device Configuration (ZKTeco) - Second -->
    <div class="card">
      <h2 class="text-xl font-semibold mb-4 flex items-center gap-2">
        <svg class="w-6 h-6 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
        </svg>
        Device Configuration (ZKTeco)
      </h2>

      <div class="space-y-4">
        <div>
          <label class="label">Pull Interval (minutes)</label>
          <input
            v-model.number="form.pull_interval_minutes"
            type="number"
            min="0"
            max="1440"
            class="input w-32"
          />
          <p class="text-sm text-gray-500 mt-1">
            How often to automatically pull data from all enabled devices (0 to disable automatic sync)
          </p>
        </div>

        <!-- Device List -->
        <div class="border rounded-lg overflow-hidden">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">IP Address</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Port</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Branch ID</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Last Pull</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-if="devices.length === 0">
                <td colspan="7" class="px-4 py-8 text-center text-gray-500">
                  No devices configured. Click "Add Device" to get started.
                </td>
              </tr>
              <tr v-for="device in devices" :key="device.id" :class="{ 'bg-gray-50': !device.enabled }">
                <td class="px-4 py-3 whitespace-nowrap">
                  <span :class="{ 'text-gray-400': !device.enabled }">{{ device.name }}</span>
                </td>
                <td class="px-4 py-3 whitespace-nowrap font-mono text-sm">
                  <span :class="{ 'text-gray-400': !device.enabled }">{{ device.ip }}</span>
                </td>
                <td class="px-4 py-3 whitespace-nowrap font-mono text-sm">
                  <span :class="{ 'text-gray-400': !device.enabled }">{{ device.port }}</span>
                </td>
                <td class="px-4 py-3 whitespace-nowrap text-sm">
                  <span :class="{ 'text-gray-400': !device.enabled }">{{ device.branch_id || '-' }}</span>
                </td>
                <td class="px-4 py-3 whitespace-nowrap">
                  <span v-if="device.enabled" class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    Enabled
                  </span>
                  <span v-else class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600">
                    Disabled
                  </span>
                </td>
                <td class="px-4 py-3 whitespace-nowrap text-sm text-gray-500">
                  {{ device.last_pull_at ? formatDateTime(device.last_pull_at) : 'Never' }}
                </td>
                <td class="px-4 py-3 whitespace-nowrap text-right text-sm">
                  <button
                    @click="testDevice(device)"
                    :disabled="testingDeviceId === device.id"
                    class="text-blue-600 hover:text-blue-800 mr-3"
                    title="Test Connection"
                  >
                    <span v-if="testingDeviceId === device.id">Testing...</span>
                    <span v-else>Test</span>
                  </button>
                  <button
                    @click="editDevice(device)"
                    class="text-gray-600 hover:text-gray-800 mr-3"
                    title="Edit"
                  >
                    Edit
                  </button>
                  <button
                    @click="confirmDeleteDevice(device)"
                    class="text-red-600 hover:text-red-800"
                    title="Delete"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <button @click="openAddDeviceModal" class="btn btn-primary">
          + Add Device
        </button>
      </div>
    </div>

    <!-- Add/Edit Device Modal -->
    <div v-if="showDeviceModal" class="fixed inset-0 z-50 flex items-center justify-center">
      <div class="absolute inset-0 bg-black bg-opacity-50" @click="closeDeviceModal"></div>
      <div class="relative bg-white rounded-lg shadow-xl w-full max-w-md mx-4">
        <div class="flex items-center justify-between p-4 border-b">
          <h3 class="text-lg font-semibold">{{ editingDevice ? 'Edit Device' : 'Add Device' }}</h3>
          <button @click="closeDeviceModal" class="text-gray-500 hover:text-gray-700">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div class="p-4 space-y-4">
          <div>
            <label class="label">Device Name</label>
            <input
              v-model="deviceForm.name"
              type="text"
              placeholder="e.g., Main Entrance, Building A"
              class="input"
            />
          </div>
          <div>
            <label class="label">IP Address</label>
            <input
              v-model="deviceForm.ip"
              type="text"
              placeholder="192.168.1.100"
              class="input"
            />
          </div>
          <div>
            <label class="label">Port</label>
            <input
              v-model.number="deviceForm.port"
              type="number"
              placeholder="4370"
              class="input"
            />
          </div>
          <div>
            <label class="label">Comm Key (Password)</label>
            <input
              v-model.number="deviceForm.comm_key"
              type="number"
              placeholder="0"
              class="input"
            />
            <p class="text-xs text-gray-500 mt-1">Leave as 0 if device has no password</p>
          </div>
          <div>
            <label class="label">Branch ID (Location)</label>
            <input
              v-model="deviceForm.branch_id"
              type="text"
              placeholder="e.g., MAIN"
              class="input"
            />
            <p class="text-xs text-gray-500 mt-1">
              Optional. Must match the employee's <strong>Location</strong> name in YAHSHUA Payroll
              (Employee &rarr; Job Information &rarr; Location). Leave blank for a single-location company.
              See Help &amp; FAQ &rarr; "What is the Branch ID for?" for details.
            </p>
          </div>
          <div v-if="editingDevice" class="flex items-center gap-2">
            <input
              type="checkbox"
              id="deviceEnabled"
              v-model="deviceForm.enabled"
              class="h-4 w-4 text-primary-600 rounded"
            />
            <label for="deviceEnabled" class="text-sm text-gray-700">Enabled</label>
          </div>
        </div>
        <div class="flex justify-end gap-2 p-4 border-t">
          <button @click="closeDeviceModal" class="btn btn-secondary">Cancel</button>
          <button
            @click="saveDevice"
            :disabled="!deviceForm.name || !deviceForm.ip || savingDevice"
            class="btn btn-primary"
          >
            <span v-if="!savingDevice">{{ editingDevice ? 'Save Changes' : 'Add Device' }}</span>
            <span v-else>Saving...</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="showDeleteModal" class="fixed inset-0 z-50 flex items-center justify-center">
      <div class="absolute inset-0 bg-black bg-opacity-50" @click="closeDeleteModal"></div>
      <div class="relative bg-white rounded-lg shadow-xl w-full max-w-sm mx-4">
        <div class="p-6">
          <h3 class="text-lg font-semibold mb-2">Delete Device</h3>
          <p class="text-gray-600 mb-4">
            Are you sure you want to delete "{{ deviceToDelete?.name }}"? This action cannot be undone.
          </p>
          <div class="flex justify-end gap-2">
            <button @click="closeDeleteModal" class="btn btn-secondary">Cancel</button>
            <button
              @click="deleteDevice"
              :disabled="deletingDevice"
              class="btn bg-red-600 text-white hover:bg-red-700"
            >
              <span v-if="!deletingDevice">Delete</span>
              <span v-else>Deleting...</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- System Logs Section -->
    <div class="card">
      <h2 class="text-xl font-semibold mb-4 flex items-center gap-2">
        <svg class="w-6 h-6 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        System Logs
      </h2>
      <p class="text-sm text-gray-500 mb-4">View application logs for debugging and troubleshooting.</p>
      <div class="flex flex-wrap gap-3">
        <button @click="openLogModal" class="btn btn-secondary">
          View System Logs
        </button>
        <button @click="openPunchLogModal" class="btn btn-secondary">
          View Device Punch Logs
        </button>
      </div>
    </div>

    <!-- Device Punch Log Modal: only punches brought in from devices -->
    <div v-if="showPunchLogModal" class="fixed inset-0 z-50 flex items-center justify-center">
      <div class="absolute inset-0 bg-black bg-opacity-50" @click="showPunchLogModal = false"></div>
      <div class="relative bg-white rounded-lg shadow-xl w-full max-w-5xl mx-4 max-h-[85vh] flex flex-col">
        <div class="flex items-center justify-between p-4 border-b">
          <div>
            <h3 class="text-lg font-semibold">Device Punch Logs</h3>
            <p class="text-sm text-gray-500">Punches brought in from the devices, filtered by the punch date.</p>
          </div>
          <button @click="showPunchLogModal = false" class="text-gray-500 hover:text-gray-700">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div class="p-4 flex-1 overflow-hidden flex flex-col">
          <div class="flex flex-wrap items-end gap-3 mb-3">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">Range</label>
              <div class="flex rounded-md border border-gray-300 overflow-hidden">
                <button
                  v-for="r in punchLogRanges"
                  :key="r.value"
                  type="button"
                  @click="applyPunchLogRange(r.value)"
                  :class="[
                    'px-3 py-2 text-sm font-medium border-r last:border-r-0 border-gray-300',
                    punchLogRange === r.value ? 'bg-primary-600 text-white' : 'bg-white text-gray-700 hover:bg-gray-50'
                  ]"
                >
                  {{ r.label }}
                </button>
              </div>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">From</label>
              <input v-model="punchLogFrom" type="date" :max="punchLogTo || undefined"
                     @change="punchLogRange = 'custom'; loadPunchLogs()" class="input" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">To</label>
              <input v-model="punchLogTo" type="date" :min="punchLogFrom || undefined"
                     @change="punchLogRange = 'custom'; loadPunchLogs()" class="input" />
            </div>
            <div class="flex-1 min-w-[12rem]">
              <label class="block text-sm font-medium text-gray-700 mb-1">Employee</label>
              <input v-model="punchLogSearch" type="text" placeholder="Search ID or name" class="input w-full" />
            </div>
            <button @click="loadPunchLogs" :disabled="loadingPunchLogs" class="btn btn-secondary">
              {{ loadingPunchLogs ? 'Loading...' : 'Refresh' }}
            </button>
            <button @click="downloadPunchLogs" :disabled="filteredPunchLogs.length === 0" class="btn btn-primary">
              Download
            </button>
          </div>

          <p class="text-sm text-gray-500 mb-2">
            {{ filteredPunchLogs.length }} punch{{ filteredPunchLogs.length === 1 ? '' : 'es' }}
            from {{ punchLogFrom }} to {{ punchLogTo }}
          </p>

          <div class="flex-1 overflow-auto bg-gray-900 rounded-lg p-4">
            <pre v-if="filteredPunchLogs.length" class="text-green-400 text-xs font-mono whitespace-pre">{{ filteredPunchLogs.join('\n') }}</pre>
            <p v-else-if="punchLogError" class="text-red-400 text-center py-8">{{ punchLogError }}</p>
            <p v-else class="text-gray-500 text-center py-8">
              {{ loadingPunchLogs ? 'Loading...' : 'No punches were pulled for this range.' }}
            </p>
          </div>
        </div>

        <div class="flex justify-end p-4 border-t">
          <button @click="showPunchLogModal = false" class="btn btn-secondary">Close</button>
        </div>
      </div>
    </div>

    <!-- Log Modal -->
    <div v-if="showLogModal" class="fixed inset-0 z-50 flex items-center justify-center">
      <div class="absolute inset-0 bg-black bg-opacity-50" @click="closeLogModal"></div>
      <div class="relative bg-white rounded-lg shadow-xl w-full max-w-4xl mx-4 max-h-[80vh] flex flex-col">
        <!-- Modal Header -->
        <div class="flex items-center justify-between p-4 border-b">
          <h3 class="text-lg font-semibold">System Logs</h3>
          <button @click="closeLogModal" class="text-gray-500 hover:text-gray-700">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <!-- Modal Body -->
        <div class="p-4 flex-1 overflow-hidden flex flex-col">
          <!-- Log File Selector -->
          <div class="flex items-center gap-4 mb-4">
            <select v-model="selectedLogFile" @change="loadLogContent" class="input w-64">
              <option value="">Select a log file...</option>
              <option v-for="file in logFiles" :key="file.filename" :value="file.filename">
                {{ formatLogDate(file.date) }} ({{ formatFileSize(file.size) }})
              </option>
            </select>
            <button @click="loadLogContent" :disabled="!selectedLogFile || loadingLog" class="btn btn-secondary">
              <span v-if="!loadingLog">Refresh</span>
              <span v-else>Loading...</span>
            </button>
            <button @click="downloadLog" :disabled="!selectedLogFile || !logContent" class="btn btn-secondary">
              Download
            </button>
            <span v-if="logInfo" class="text-sm text-gray-500">
              Showing {{ logInfo.showing_lines }} of {{ logInfo.total_lines }} lines
            </span>
          </div>

          <!-- Log Content -->
          <div class="flex-1 overflow-auto bg-gray-900 rounded-lg p-4">
            <pre v-if="logContent" class="text-green-400 text-xs font-mono whitespace-pre-wrap">{{ logContent }}</pre>
            <p v-else class="text-gray-500 text-center py-8">Select a log file to view its contents</p>
          </div>
        </div>

        <!-- Modal Footer -->
        <div class="flex justify-end p-4 border-t">
          <button @click="closeLogModal" class="btn btn-secondary">Close</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import bridgeService from '../services/bridge'
import { useToast } from '../composables/useToast'

const { success, error, info } = useToast()

const DEFAULT_PUSH_URL = 'https://yahshuapayroll.com/api'

const form = ref({
  pull_interval_minutes: 30,
  push_url: DEFAULT_PUSH_URL,
  push_username: '',
  push_password: '',
  push_interval_minutes: 15
})

const saving = ref(false)
const configLoaded = ref(false)  // Prevent auto-save on initial load

// Debounce helper
let saveTimeout = null
const debouncedSave = () => {
  if (!configLoaded.value) return  // Don't save during initial load

  if (saveTimeout) clearTimeout(saveTimeout)
  saveTimeout = setTimeout(async () => {
    await saveConfig()
  }, 500)
}

// Auto-save when intervals or URL change
watch(() => form.value.pull_interval_minutes, debouncedSave)
watch(() => form.value.push_interval_minutes, debouncedSave)
watch(() => form.value.push_url, debouncedSave)

// Payroll login state
const pushLoggedIn = ref(false)
const pushUserLogged = ref('')
const pushTokenCreatedAt = ref('')
const loggingIn = ref(false)
const loggingOut = ref(false)

// Device management state
const devices = ref([])
const showDeviceModal = ref(false)
const showDeleteModal = ref(false)
const editingDevice = ref(null)
const deviceToDelete = ref(null)
const savingDevice = ref(false)
const deletingDevice = ref(false)
const testingDeviceId = ref(null)
const deviceForm = ref({
  name: '',
  ip: '',
  port: 4370,
  comm_key: 0,
  branch_id: '',
  enabled: true
})

// System logs state
const showLogModal = ref(false)
const logFiles = ref([])
const selectedLogFile = ref('')
const logContent = ref('')
const logInfo = ref(null)
const loadingLog = ref(false)

const loadConfig = async () => {
  configLoaded.value = false  // Prevent auto-save during load
  try {
    const result = await bridgeService.getApiConfig()
    if (result.data) {
      form.value = {
        pull_interval_minutes: result.data.pull_interval_minutes || 30,
        push_url: result.data.push_url || DEFAULT_PUSH_URL,
        push_username: result.data.push_username || '',
        push_password: '',  // Never prefill password
        push_interval_minutes: result.data.push_interval_minutes || 15
      }

      // Set Payroll login state
      pushLoggedIn.value = result.data.push_token_exists || false
      pushUserLogged.value = result.data.push_user_logged || ''
      pushTokenCreatedAt.value = result.data.push_token_created_at || ''
    }

    // Load devices
    await loadDevices()
  } catch (err) {
    console.error('Error loading config:', err)
    error('Failed to load configuration')
  } finally {
    // Allow auto-save after config is loaded
    setTimeout(() => {
      configLoaded.value = true
    }, 100)
  }
}

const loadDevices = async () => {
  try {
    const result = await bridgeService.getDevices()
    if (result.success) {
      devices.value = result.data || []
    }
  } catch (err) {
    console.error('Error loading devices:', err)
  }
}

const saveConfig = async () => {
  saving.value = true
  try {
    await bridgeService.updateApiConfig(form.value)
    info('Settings saved')
  } catch (err) {
    console.error('Error saving config:', err)
    error('Failed to save settings')
  } finally {
    saving.value = false
  }
}

// Device management functions
const openAddDeviceModal = () => {
  editingDevice.value = null
  deviceForm.value = {
    name: '',
    ip: '',
    port: 4370,
    comm_key: 0,
    branch_id: '',
    enabled: true
  }
  showDeviceModal.value = true
}

const editDevice = (device) => {
  editingDevice.value = device
  deviceForm.value = {
    name: device.name,
    ip: device.ip,
    port: device.port,
    comm_key: device.comm_key || 0,
    branch_id: device.branch_id || '',
    enabled: !!device.enabled
  }
  showDeviceModal.value = true
}

const closeDeviceModal = () => {
  showDeviceModal.value = false
  editingDevice.value = null
}

const saveDevice = async () => {
  savingDevice.value = true
  try {
    if (editingDevice.value) {
      // Update existing device
      await bridgeService.updateDevice(
        editingDevice.value.id,
        deviceForm.value.name,
        deviceForm.value.ip,
        deviceForm.value.port,
        deviceForm.value.comm_key || 0,
        deviceForm.value.branch_id || '',
        deviceForm.value.enabled
      )
      success('Device updated successfully')
    } else {
      // Add new device
      await bridgeService.addDevice(
        deviceForm.value.name,
        deviceForm.value.ip,
        deviceForm.value.port,
        deviceForm.value.comm_key || 0,
        deviceForm.value.branch_id || ''
      )
      success('Device added successfully')
    }
    closeDeviceModal()
    await loadDevices()
  } catch (err) {
    error(`Failed to save device: ${err.message}`)
  } finally {
    savingDevice.value = false
  }
}

const confirmDeleteDevice = (device) => {
  deviceToDelete.value = device
  showDeleteModal.value = true
}

const closeDeleteModal = () => {
  showDeleteModal.value = false
  deviceToDelete.value = null
}

const deleteDevice = async () => {
  if (!deviceToDelete.value) return

  deletingDevice.value = true
  try {
    await bridgeService.deleteDevice(deviceToDelete.value.id)
    success('Device deleted successfully')
    closeDeleteModal()
    await loadDevices()
  } catch (err) {
    error(`Failed to delete device: ${err.message}`)
  } finally {
    deletingDevice.value = false
  }
}

const testDevice = async (device) => {
  testingDeviceId.value = device.id
  try {
    const result = await bridgeService.testDeviceConnection(device.id)
    if (result.success) {
      success(result.message)
    } else {
      error(result.error || 'Connection test failed')
    }
  } catch (err) {
    error(`Connection test failed: ${err.message}`)
  } finally {
    testingDeviceId.value = null
  }
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return ''
  try {
    const date = new Date(dateStr)
    return date.toLocaleString()
  } catch {
    return dateStr
  }
}

const loginPush = async () => {
  loggingIn.value = true
  try {
    const result = await bridgeService.loginPush(form.value.push_username, form.value.push_password)
    if (result.success) {
      pushLoggedIn.value = true
      pushUserLogged.value = result.user_logged
      pushTokenCreatedAt.value = new Date().toLocaleString()
      form.value.push_password = ''  // Clear password from form
      success(result.message)
    } else {
      error(result.error || 'Login failed')
    }
  } catch (err) {
    error(`Login failed: ${err.message}`)
  } finally {
    loggingIn.value = false
  }
}

const logoutPush = async () => {
  loggingOut.value = true
  try {
    const result = await bridgeService.logoutPush()
    if (result.success) {
      pushLoggedIn.value = false
      pushUserLogged.value = ''
      pushTokenCreatedAt.value = ''
      success('Logged out successfully')
    }
  } catch (err) {
    error(`Logout failed: ${err.message}`)
  } finally {
    loggingOut.value = false
  }
}

// System log functions
const openLogModal = async () => {
  showLogModal.value = true
  selectedLogFile.value = ''
  logContent.value = ''
  logInfo.value = null

  try {
    const result = await bridgeService.getSystemLogFiles()
    if (result.success) {
      logFiles.value = result.data
      // Auto-select first (most recent) file
      if (logFiles.value.length > 0) {
        selectedLogFile.value = logFiles.value[0].filename
        await loadLogContent()
      }
    }
  } catch (err) {
    console.error('Error loading log files:', err)
    error('Failed to load log files')
  }
}

const closeLogModal = () => {
  showLogModal.value = false
}

const loadLogContent = async () => {
  if (!selectedLogFile.value) return

  loadingLog.value = true
  try {
    const result = await bridgeService.getSystemLogContent(selectedLogFile.value)
    if (result.success) {
      logContent.value = result.data.content
      logInfo.value = result.data
    } else {
      error(result.error || 'Failed to load log content')
    }
  } catch (err) {
    console.error('Error loading log content:', err)
    error('Failed to load log content')
  } finally {
    loadingLog.value = false
  }
}

const formatLogDate = (dateStr) => {
  // Convert YYYYMMDD to readable format
  if (!dateStr || dateStr.length !== 8) return dateStr
  const year = dateStr.substring(0, 4)
  const month = dateStr.substring(4, 6)
  const day = dateStr.substring(6, 8)
  return `${year}-${month}-${day}`
}

const formatFileSize = (bytes) => {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

// ---------------------------------------------------------------------------
// Device punch logs (PULLED lines only)
// ---------------------------------------------------------------------------
const showPunchLogModal = ref(false)
const punchLogs = ref([])
const punchLogFrom = ref('')
const punchLogTo = ref('')
const punchLogSearch = ref('')
const punchLogError = ref('')
const loadingPunchLogs = ref(false)
const punchLogRange = ref('daily')
const punchLogRanges = [
  { value: 'daily', label: 'Daily' },
  { value: 'weekly', label: 'Weekly' },
  { value: 'monthly', label: 'Monthly' },
  { value: 'custom', label: 'Custom' }
]

// Local YYYY-MM-DD (not toISOString, which is UTC)
const localDate = (d) => {
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

// Daily = today, Weekly = Monday to today, Monthly = 1st to today, Custom = keep the dates
const applyPunchLogRange = (range) => {
  punchLogRange.value = range
  const today = new Date()
  if (range === 'custom') return
  let from = today
  if (range === 'weekly') {
    from = new Date(today)
    from.setDate(today.getDate() - ((today.getDay() + 6) % 7))
  } else if (range === 'monthly') {
    from = new Date(today.getFullYear(), today.getMonth(), 1)
  }
  punchLogFrom.value = localDate(from)
  punchLogTo.value = localDate(today)
  loadPunchLogs()
}

const loadPunchLogs = async () => {
  if (!punchLogFrom.value || !punchLogTo.value || punchLogFrom.value > punchLogTo.value) return
  loadingPunchLogs.value = true
  punchLogError.value = ''
  try {
    const result = await bridgeService.getDevicePunchLogs(punchLogFrom.value, punchLogTo.value)
    if (result.success) {
      punchLogs.value = result.data.lines
    } else {
      punchLogs.value = []
      punchLogError.value = result.error || 'Could not read the punch logs.'
    }
  } catch (err) {
    punchLogs.value = []
    punchLogError.value = err.message
  } finally {
    loadingPunchLogs.value = false
  }
}

// Employee search on the ID and name columns of each line
const filteredPunchLogs = computed(() => {
  const q = punchLogSearch.value.trim().toLowerCase()
  if (!q) return punchLogs.value
  return punchLogs.value.filter((line) => {
    const fields = line.split(' | ')
    return (fields[1] || '').toLowerCase().includes(q) || (fields[2] || '').toLowerCase().includes(q)
  })
})

const openPunchLogModal = () => {
  showPunchLogModal.value = true
  punchLogSearch.value = ''
  applyPunchLogRange(punchLogRange.value === 'custom' && punchLogFrom.value ? 'custom' : punchLogRange.value)
  if (punchLogRange.value === 'custom') loadPunchLogs()
}

const downloadPunchLogs = () => {
  if (!filteredPunchLogs.value.length) return
  const blob = new Blob([filteredPunchLogs.value.join('\r\n') + '\r\n'], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `device-punch-logs_${punchLogFrom.value}_to_${punchLogTo.value}.txt`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

const downloadLog = () => {
  if (!logContent.value || !selectedLogFile.value) return

  const blob = new Blob([logContent.value], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = selectedLogFile.value
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

onMounted(async () => {
  await bridgeService.whenReady()
  await loadConfig()
})
</script>
