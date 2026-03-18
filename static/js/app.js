/**
 * Task Management App — Vanilla JS SPA
 *
 * Features: login/logout, task CRUD, filtering by status/priority/category,
 * CSV export, accessible dark-theme UI.
 */

'use strict';

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------
const state = {
  tasks: [],
  filters: { status: '', priority: '', category: '' },
  editingTaskId: null,
  deletingTaskId: null,
  currentUsername: '',
};

// ---------------------------------------------------------------------------
// DOM references
// ---------------------------------------------------------------------------
const loginScreen   = document.getElementById('login-screen');
const appScreen     = document.getElementById('app-screen');
const loginForm     = document.getElementById('login-form');
const loginError    = document.getElementById('login-error');
const usernameDisp  = document.getElementById('username-display');
const logoutBtn     = document.getElementById('logout-btn');
const exportBtn     = document.getElementById('export-btn');
const newTaskBtn    = document.getElementById('new-task-btn');
const taskList      = document.getElementById('task-list');
const emptyMsg      = document.getElementById('empty-msg');
const taskModal     = document.getElementById('task-modal');
const modalTitle    = document.getElementById('modal-title');
const modalClose    = document.getElementById('modal-close');
const modalCancel   = document.getElementById('modal-cancel');
const taskForm      = document.getElementById('task-form');
const formError     = document.getElementById('form-error');
const confirmModal  = document.getElementById('confirm-modal');
const confirmOk     = document.getElementById('confirm-ok');
const confirmCancel = document.getElementById('confirm-cancel');
const categoryFilterList = document.getElementById('category-filter-list');
const taskListHeading    = document.getElementById('task-list-heading');

// Task form fields
const fId       = document.getElementById('task-id');
const fTitle    = document.getElementById('task-title');
const fDesc     = document.getElementById('task-description');
const fCategory = document.getElementById('task-category');
const fPriority = document.getElementById('task-priority');
const fStatus   = document.getElementById('task-status');
const fDue      = document.getElementById('task-due');

// ---------------------------------------------------------------------------
// API helpers
// ---------------------------------------------------------------------------
async function apiFetch(method, path, body = null) {
  const opts = {
    method,
    credentials: 'same-origin',
    headers: {},
  };
  if (body) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const resp = await fetch(path, opts);
  if (resp.status === 204) return null;
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(data.detail || `HTTP ${resp.status}`);
  return data;
}

// ---------------------------------------------------------------------------
// Auth
// ---------------------------------------------------------------------------
async function handleLogin(e) {
  e.preventDefault();
  hideError(loginError);

  const username = document.getElementById('username').value.trim();
  const password = document.getElementById('password').value;

  if (!username || !password) {
    showError(loginError, 'Please enter your username and password.');
    return;
  }

  try {
    const data = await apiFetch('POST', '/api/login', { username, password });
    state.currentUsername = data.username || username;
    showApp();
  } catch (_err) {
    showError(loginError, 'Invalid username or password.');
  }
}

async function handleLogout() {
  await apiFetch('POST', '/api/logout').catch(() => {});
  showLogin();
}

function showApp() {
  loginScreen.hidden = true;
  appScreen.hidden = false;
  usernameDisp.textContent = state.currentUsername;
  loadTasks();
}

function showLogin() {
  appScreen.hidden = true;
  loginScreen.hidden = false;
  loginForm.reset();
  state.filters = { status: '', priority: '', category: '' };
  state.currentUsername = '';
}

// ---------------------------------------------------------------------------
// Tasks — load & render
// ---------------------------------------------------------------------------
async function loadTasks() {
  taskList.setAttribute('aria-busy', 'true');
  try {
    const params = new URLSearchParams();
    if (state.filters.status)   params.set('status',   state.filters.status);
    if (state.filters.priority) params.set('priority', state.filters.priority);
    if (state.filters.category) params.set('category', state.filters.category);
    const qs = params.toString();
    state.tasks = await apiFetch('GET', `/api/tasks${qs ? '?' + qs : ''}`);
    renderTasks();
    updateCategoryFilter();
    updateHeading();
  } catch (err) {
    console.error('Failed to load tasks:', err);
  } finally {
    taskList.setAttribute('aria-busy', 'false');
  }
}

function renderTasks() {
  // Remove existing task cards (keep the empty-msg element in place)
  Array.from(taskList.querySelectorAll('.task-card')).forEach(el => el.remove());

  if (state.tasks.length === 0) {
    emptyMsg.hidden = false;
    return;
  }
  emptyMsg.hidden = true;

  state.tasks.forEach(task => {
    taskList.appendChild(buildTaskCard(task));
  });
}

/**
 * Build a task card using safe DOM APIs only — no innerHTML with user data.
 */
function buildTaskCard(task) {
  const STATUS_LABELS = { todo: 'To Do', in_progress: 'In Progress', done: 'Done' };

  const card = document.createElement('article');
  card.className = `task-card priority-${task.priority} status-${task.status}`;
  card.setAttribute('role', 'listitem');
  card.dataset.taskId = String(task.id);

  // --- Body ---
  const body = document.createElement('div');
  body.className = 'task-body';

  const titleEl = document.createElement('div');
  titleEl.className = 'task-title';
  titleEl.textContent = task.title;
  body.appendChild(titleEl);

  if (task.description) {
    const descEl = document.createElement('div');
    descEl.className = 'task-desc';
    descEl.textContent = task.description;
    body.appendChild(descEl);
  }

  const meta = document.createElement('div');
  meta.className = 'task-meta';

  const catBadge = document.createElement('span');
  catBadge.className = 'badge badge-category';
  catBadge.textContent = task.category;
  meta.appendChild(catBadge);

  const statusBadge = document.createElement('span');
  statusBadge.className = `badge badge-status-${task.status}`;
  statusBadge.textContent = STATUS_LABELS[task.status] || task.status;
  meta.appendChild(statusBadge);

  if (task.due_date) {
    const dueEl = document.createElement('span');
    dueEl.className = 'task-due';
    dueEl.textContent = `Due: ${task.due_date}`;
    meta.appendChild(dueEl);
  }

  body.appendChild(meta);
  card.appendChild(body);

  // --- Actions ---
  const actions = document.createElement('div');
  actions.className = 'task-actions';

  const editBtn = document.createElement('button');
  editBtn.className = 'task-action-btn edit-btn';
  editBtn.textContent = 'Edit';
  editBtn.setAttribute('aria-label', `Edit ${task.title}`);
  editBtn.addEventListener('click', () => openEditModal(task));
  actions.appendChild(editBtn);

  const delBtn = document.createElement('button');
  delBtn.className = 'task-action-btn delete-btn';
  delBtn.textContent = 'Delete';
  delBtn.setAttribute('aria-label', `Delete ${task.title}`);
  delBtn.addEventListener('click', () => openConfirmDelete(task.id));
  actions.appendChild(delBtn);

  card.appendChild(actions);
  return card;
}

function updateCategoryFilter() {
  const categories = [...new Set(state.tasks.map(t => t.category))].sort();
  // Remove previously generated dynamic items
  Array.from(categoryFilterList.querySelectorAll('[data-dynamic]')).forEach(el => el.remove());

  categories.forEach(cat => {
    const li = document.createElement('li');
    li.dataset.dynamic = '1';

    const btn = document.createElement('button');
    btn.className = 'filter-btn';
    if (state.filters.category === cat) btn.classList.add('active');
    btn.dataset.filter = 'category';
    btn.dataset.value = cat;
    btn.textContent = cat;
    btn.addEventListener('click', () => applyFilter('category', cat, btn));

    li.appendChild(btn);
    categoryFilterList.appendChild(li);
  });
}

function updateHeading() {
  const STATUS_LABELS = { todo: 'To Do', in_progress: 'In Progress', done: 'Done' };
  const parts = [];
  if (state.filters.status)   parts.push(STATUS_LABELS[state.filters.status] || state.filters.status);
  if (state.filters.priority) parts.push(capitalize(state.filters.priority) + ' Priority');
  if (state.filters.category) parts.push(capitalize(state.filters.category));
  taskListHeading.textContent = parts.length ? parts.join(' \u00b7 ') + ' Tasks' : 'All Tasks';
}

// ---------------------------------------------------------------------------
// Filters
// ---------------------------------------------------------------------------
document.querySelectorAll('.filter-btn[data-filter]').forEach(btn => {
  btn.addEventListener('click', () => applyFilter(btn.dataset.filter, btn.dataset.value, btn));
});

function applyFilter(filterKey, value, clickedBtn) {
  state.filters[filterKey] = value;

  document.querySelectorAll(`.filter-btn[data-filter="${filterKey}"]`).forEach(b => {
    b.classList.toggle('active', b.dataset.value === value);
  });

  loadTasks();
}

// ---------------------------------------------------------------------------
// Task Modal — open/close/submit
// ---------------------------------------------------------------------------
newTaskBtn.addEventListener('click', openNewModal);
modalClose.addEventListener('click', () => closeModal(taskModal));
modalCancel.addEventListener('click', () => closeModal(taskModal));
taskForm.addEventListener('submit', handleTaskSubmit);

function openNewModal() {
  state.editingTaskId = null;
  modalTitle.textContent = 'New Task';
  taskForm.reset();
  fCategory.value = 'general';
  fPriority.value = 'medium';
  fStatus.value = 'todo';
  hideError(formError);
  openModal(taskModal);
  fTitle.focus();
}

function openEditModal(task) {
  state.editingTaskId = task.id;
  modalTitle.textContent = 'Edit Task';
  fId.value = task.id;
  fTitle.value = task.title;
  fDesc.value = task.description || '';
  fCategory.value = task.category;
  fPriority.value = task.priority;
  fStatus.value = task.status;
  fDue.value = task.due_date || '';
  hideError(formError);
  openModal(taskModal);
  fTitle.focus();
}

async function handleTaskSubmit(e) {
  e.preventDefault();
  hideError(formError);

  const title = fTitle.value.trim();
  if (!title) {
    showError(formError, 'Title is required.');
    fTitle.focus();
    return;
  }

  const payload = {
    title,
    description: fDesc.value.trim() || null,
    category: fCategory.value.trim() || 'general',
    priority: fPriority.value,
    status: fStatus.value,
    due_date: fDue.value || null,
  };

  try {
    if (state.editingTaskId) {
      await apiFetch('PUT', `/api/tasks/${state.editingTaskId}`, payload);
    } else {
      await apiFetch('POST', '/api/tasks', payload);
    }
    closeModal(taskModal);
    await loadTasks();
  } catch (err) {
    showError(formError, err.message || 'Failed to save task.');
  }
}

// ---------------------------------------------------------------------------
// Confirm Delete Modal
// ---------------------------------------------------------------------------
confirmCancel.addEventListener('click', closeConfirmModal);

function openConfirmDelete(taskId) {
  state.deletingTaskId = taskId;
  openModal(confirmModal);
  confirmOk.focus();
}

confirmOk.addEventListener('click', async () => {
  if (!state.deletingTaskId) return;
  try {
    await apiFetch('DELETE', `/api/tasks/${state.deletingTaskId}`);
  } catch (err) {
    console.error('Delete failed:', err);
  } finally {
    closeConfirmModal();
    await loadTasks();
  }
});

function closeConfirmModal() {
  state.deletingTaskId = null;
  closeModal(confirmModal);
}

// ---------------------------------------------------------------------------
// Modal open/close helpers
// ---------------------------------------------------------------------------
function openModal(modal) {
  modal.hidden = false;
  document.body.style.overflow = 'hidden';
}

function closeModal(modal) {
  modal.hidden = true;
  document.body.style.overflow = '';
}

// Close on overlay click
[taskModal, confirmModal].forEach(modal => {
  modal.addEventListener('click', e => {
    if (e.target !== modal) return;
    if (modal === taskModal) closeModal(taskModal);
    else closeConfirmModal();
  });
});

// Close modals on Escape key
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (!taskModal.hidden)    closeModal(taskModal);
  if (!confirmModal.hidden) closeConfirmModal();
});

// ---------------------------------------------------------------------------
// Export CSV
// ---------------------------------------------------------------------------
exportBtn.addEventListener('click', () => {
  window.location.href = '/api/tasks/export';
});

// ---------------------------------------------------------------------------
// Logout
// ---------------------------------------------------------------------------
logoutBtn.addEventListener('click', handleLogout);

// ---------------------------------------------------------------------------
// Login form submit
// ---------------------------------------------------------------------------
loginForm.addEventListener('submit', handleLogin);

// ---------------------------------------------------------------------------
// Utility helpers
// ---------------------------------------------------------------------------
function showError(el, msg) {
  el.textContent = msg;
  el.hidden = false;
}

function hideError(el) {
  el.textContent = '';
  el.hidden = true;
}

function capitalize(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1);
}

// ---------------------------------------------------------------------------
// Boot — check existing session by probing the tasks endpoint
// ---------------------------------------------------------------------------
(async function boot() {
  try {
    state.tasks = await apiFetch('GET', '/api/tasks');
    state.currentUsername = '';
    showApp();
  } catch (_) {
    // No valid session — login screen is already visible by default
  }
}());
