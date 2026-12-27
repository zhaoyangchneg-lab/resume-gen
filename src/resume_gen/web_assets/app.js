/* global window, document, localStorage, fetch, navigator, Blob, URL, AbortController */
(() => {
  'use strict';

  const STORAGE_KEY = 'resume-gen-web-draft-v1';
  const LIST_TYPES = ['education', 'experience', 'projects'];

  const LIST_CONFIG = {
    education: {
      title: '教育经历',
      empty: '还没有教育经历。点击下方按钮，添加第一条。',
      hasHighlights: false,
      fields: [
        { key: 'school', label: '学校', placeholder: '例如：华东师范大学', span2: true },
        { key: 'degree', label: '学历', placeholder: '例如：本科' },
        { key: 'major', label: '专业', placeholder: '例如：计算机科学与技术' },
      ],
    },
    experience: {
      title: '工作经历',
      empty: '还没有工作 / 实习经历。点击下方按钮添加。',
      hasHighlights: true,
      fields: [
        { key: 'company', label: '公司 / 组织', placeholder: '例如：云帆数据' },
        { key: 'role', label: '职位', placeholder: '例如：高级后端工程师' },
      ],
    },
    projects: {
      title: '项目经历',
      empty: '还没有项目经历。点击下方按钮添加。',
      hasHighlights: true,
      fields: [
        { key: 'name', label: '项目名称', placeholder: '例如：resume_gen' },
        { key: 'role', label: '担任角色', placeholder: '例如：独立开发' },
      ],
    },
  };

  const BASIC_FIELDS = [
    { id: 'field-name', path: ['name'] },
    { id: 'field-title', path: ['title'] },
    { id: 'field-email', path: ['contact', 'email'] },
    { id: 'field-phone', path: ['contact', 'phone'] },
    { id: 'field-location', path: ['contact', 'location'] },
    { id: 'field-summary', path: ['summary'] },
  ];

  const $ = (id) => document.getElementById(id);

  function emptyState() {
    return {
      name: '',
      title: '',
      contact: { email: '', phone: '', location: '' },
      summary: '',
      education: [],
      experience: [],
      projects: [],
    };
  }

  function asText(value) {
    return typeof value === 'string' ? value : '';
  }

  function normalizeHighlights(value) {
    if (Array.isArray(value)) {
      return value.filter((item) => typeof item === 'string');
    }
    if (typeof value === 'string') {
      return value.split(/\r?\n/);
    }
    return [];
  }

  function normalizeEntry(type, raw) {
    const src = raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {};
    const config = LIST_CONFIG[type];
    const entry = { start: asText(src.start), end: asText(src.end) };
    for (const field of config.fields) {
      entry[field.key] = asText(src[field.key]);
    }
    if (config.hasHighlights) {
      entry.highlights = normalizeHighlights(src.highlights);
    }
    return entry;
  }

  function normalizeState(raw) {
    const state = emptyState();
    if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
      return state;
    }
    state.name = asText(raw.name);
    state.title = asText(raw.title);
    state.summary = asText(raw.summary);
    if (raw.contact && typeof raw.contact === 'object' && !Array.isArray(raw.contact)) {
      state.contact.email = asText(raw.contact.email);
      state.contact.phone = asText(raw.contact.phone);
      state.contact.location = asText(raw.contact.location);
    }
    for (const type of LIST_TYPES) {
      if (Array.isArray(raw[type])) {
        state[type] = raw[type]
          .filter((entry) => entry && typeof entry === 'object' && !Array.isArray(entry))
          .map((entry) => normalizeEntry(type, entry));
      }
    }
    return state;
  }

  function getPath(obj, path) {
    return path.reduce((current, key) => (current ? current[key] : undefined), obj);
  }

  function setPath(obj, path, value) {
    let current = obj;
    for (let index = 0; index < path.length - 1; index += 1) {
      current = current[path[index]];
    }
    current[path[path.length - 1]] = value;
  }

  let state = emptyState();
  let latestMarkdown = '';
  let hasValidResult = false;
  let renderTimer = 0;
  let renderController = null;
  let renderSequence = 0;
  let toastTimer = 0;

  function saveDraft() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (error) {
      /* 浏览器禁用本地存储时忽略即可，页面功能不受影响。 */
    }
  }

  function showToast(message) {
    const toast = $('toast');
    toast.textContent = message;
    toast.classList.add('show');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove('show'), 2300);
  }

  function setStatus(kind, text) {
    const pill = $('status-pill');
    pill.className = 'status-pill ' + kind;
    pill.textContent = text;
  }

  function setActionsEnabled(enabled) {
    $('copy-md').disabled = !enabled;
    $('download-md').disabled = !enabled;
  }

  function escapeHtml(value) {
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
    return String(value).replace(/[&<>"']/g, (char) => map[char]);
  }

  /**
   * 把 renderer.render() 的输出（仅含 # / ## / ### / - 列表 / 段落 / 空行）
   * 转成用于安全预览的 HTML。所有用户文本先转义，不执行内容里的 HTML。
   */
  function markdownToHtml(markdown) {
    const text = String(markdown || '').replace(/\r\n/g, '\n');
    if (!text.trim()) {
      return '<p class="paper-empty">（空简历：没有任何可显示的资料）</p>';
    }

    const out = [];
    let inList = false;
    let paragraph = null;

    const closeList = () => {
      if (inList) {
        out.push('</ul>');
        inList = false;
      }
    };
    const closeParagraph = () => {
      if (paragraph !== null) {
        out.push('<p>' + paragraph + '</p>');
        paragraph = null;
      }
    };

    for (const line of text.split('\n')) {
      if (line.startsWith('### ')) {
        closeList();
        closeParagraph();
        out.push('<h3>' + escapeHtml(line.slice(4)) + '</h3>');
      } else if (line.startsWith('## ')) {
        closeList();
        closeParagraph();
        out.push('<h2>' + escapeHtml(line.slice(3)) + '</h2>');
      } else if (line.startsWith('# ')) {
        closeList();
        closeParagraph();
        out.push('<h1>' + escapeHtml(line.slice(2)) + '</h1>');
      } else if (line.startsWith('- ')) {
        closeParagraph();
        if (!inList) {
          out.push('<ul>');
          inList = true;
        }
        out.push('<li>' + escapeHtml(line.slice(2)) + '</li>');
      } else if (line.trim() === '') {
        closeList();
        closeParagraph();
      } else {
        closeList();
        const escaped = escapeHtml(line);
        paragraph = paragraph === null ? escaped : paragraph + '<br>' + escaped;
      }
    }
    closeList();
    closeParagraph();
    return out.join('');
  }

  function showSuccess(data) {
    const wasValid = hasValidResult;
    hasValidResult = true;
    latestMarkdown = typeof data.markdown === 'string' ? data.markdown : '';
    $('error-box').hidden = true;
    $('error-list').replaceChildren();
    $('preview-shell').classList.remove('is-stale');
    setStatus('ok', data.bytes > 0 ? '已生成' : '空简历');
    $('resume-paper').innerHTML = markdownToHtml(latestMarkdown);
    $('markdown-view').textContent = latestMarkdown;
    $('meta-lines').textContent = data.lines + ' 行';
    $('meta-bytes').textContent = data.bytes + ' 字节 · UTF-8 / LF';
    setActionsEnabled(true);
    if (!wasValid) {
      // 首次生成或从错误恢复时，把预览滚回顶部；之后连续编辑不改动用户滚动位置。
      $('preview-scroll').scrollTop = 0;
      window.requestAnimationFrame(() => {
        if (hasValidResult) {
          $('preview-scroll').scrollTop = 0;
        }
      });
    }
  }

  function showErrors(errors) {
    hasValidResult = false;
    latestMarkdown = '';
    setActionsEnabled(false);
    const box = $('error-box');
    const list = $('error-list');
    list.replaceChildren();
    for (const message of errors) {
      const item = document.createElement('li');
      item.textContent = message;
      list.append(item);
    }
    box.hidden = false;
    $('preview-shell').classList.add('is-stale');
    setStatus('error', '请修正输入');
    $('meta-lines').textContent = '未生成';
    $('meta-bytes').textContent = '请修正错误后重试';
  }

  function buildProfile() {
    const profile = {
      name: state.name,
      title: state.title,
      contact: {
        email: state.contact.email,
        phone: state.contact.phone,
        location: state.contact.location,
      },
      summary: state.summary,
    };
    for (const type of LIST_TYPES) {
      const config = LIST_CONFIG[type];
      profile[type] = state[type].map((entry) => {
        const out = {};
        for (const field of config.fields) {
          out[field.key] = entry[field.key] || '';
        }
        out.start = entry.start || '';
        out.end = entry.end || '';
        if (config.hasHighlights) {
          out.highlights = Array.isArray(entry.highlights) ? entry.highlights.slice() : [];
        }
        return out;
      });
    }
    return profile;
  }

  async function renderNow() {
    if (renderController) {
      renderController.abort();
    }
    const controller = new AbortController();
    renderController = controller;
    const sequence = ++renderSequence;
    setStatus('busy', '正在生成…');

    try {
      const response = await fetch('/api/render', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ profile: buildProfile() }),
        signal: controller.signal,
        cache: 'no-store',
      });
      let data;
      try {
        data = await response.json();
      } catch (error) {
        throw new Error('服务返回了无法解析的响应');
      }
      if (sequence !== renderSequence) {
        return;
      }
      if (response.ok && data && data.ok) {
        showSuccess(data);
      } else {
        showErrors(Array.isArray(data && data.errors) ? data.errors : ['生成失败，请检查输入。']);
      }
    } catch (error) {
      if (error && error.name === 'AbortError') {
        return;
      }
      if (sequence !== renderSequence) {
        return;
      }
      showErrors(['无法连接本地服务：请确认终端里的 python -m resume_gen.web 仍在运行。']);
    }
  }

  function scheduleRender() {
    window.clearTimeout(renderTimer);
    renderTimer = window.setTimeout(renderNow, 160);
  }

  function fillBasicInputs() {
    for (const field of BASIC_FIELDS) {
      $(field.id).value = getPath(state, field.path);
    }
  }

  function bindBasicInputs() {
    for (const field of BASIC_FIELDS) {
      $(field.id).addEventListener('input', (event) => {
        setPath(state, field.path, event.target.value);
        saveDraft();
        scheduleRender();
      });
    }
  }

  function makeField({ label, placeholder, value, onInput, textarea = false, rows = 3, span2 = false, title = '' }) {
    const wrapper = document.createElement('label');
    wrapper.className = 'field' + (span2 ? ' span-2' : '');
    const caption = document.createElement('span');
    caption.textContent = label;
    wrapper.append(caption);

    const control = document.createElement(textarea ? 'textarea' : 'input');
    if (textarea) {
      control.rows = rows;
    } else {
      control.type = 'text';
    }
    control.value = value;
    control.placeholder = placeholder;
    control.autocomplete = 'off';
    control.spellcheck = false;
    if (title) {
      control.title = title;
    }
    control.addEventListener('input', () => {
      onInput(control.value);
      saveDraft();
      scheduleRender();
    });
    wrapper.append(control);
    return wrapper;
  }

  function renderList(type) {
    const config = LIST_CONFIG[type];
    const container = $('list-' + type);
    container.replaceChildren();
    const entries = state[type];

    if (!entries.length) {
      const empty = document.createElement('p');
      empty.className = 'empty-list';
      empty.textContent = config.empty;
      container.append(empty);
      return;
    }

    entries.forEach((entry, index) => {
      const card = document.createElement('article');
      card.className = 'entry-card';

      const head = document.createElement('header');
      head.className = 'entry-head';
      const badge = document.createElement('span');
      badge.className = 'entry-index';
      badge.textContent = config.title + ' ' + String(index + 1).padStart(2, '0');
      const remove = document.createElement('button');
      remove.type = 'button';
      remove.className = 'remove-btn';
      remove.textContent = '移除';
      remove.addEventListener('click', () => {
        state[type].splice(index, 1);
        renderList(type);
        saveDraft();
        scheduleRender();
      });
      head.append(badge, remove);

      const grid = document.createElement('div');
      grid.className = 'form-grid';

      for (const field of config.fields) {
        grid.append(makeField({
          label: field.label,
          placeholder: field.placeholder,
          value: entry[field.key] || '',
          span2: Boolean(field.span2),
          onInput: (value) => { entry[field.key] = value; },
        }));
      }

      grid.append(makeField({
        label: '开始时间',
        placeholder: 'YYYY-MM',
        value: entry.start || '',
        title: '格式：YYYY-MM，例如 2021-03',
        onInput: (value) => { entry.start = value; },
      }));
      grid.append(makeField({
        label: '结束时间',
        placeholder: 'YYYY-MM 或 至今',
        value: entry.end || '',
        title: '格式：YYYY-MM 或 至今；留空时只显示开始时间',
        onInput: (value) => { entry.end = value; },
      }));

      if (config.hasHighlights) {
        grid.append(makeField({
          label: '亮点 / 要点（每行一条）',
          placeholder: '例如：负责订单服务重构，接口延迟下降 30%',
          value: (entry.highlights || []).join('\n'),
          textarea: true,
          rows: 3,
          span2: true,
          onInput: (value) => { entry.highlights = value.split(/\r?\n/); },
        }));
      }

      card.append(head, grid);
      container.append(card);
    });
  }

  function renderAllLists() {
    for (const type of LIST_TYPES) {
      renderList(type);
    }
  }

  function addEntry(type) {
    const config = LIST_CONFIG[type];
    const entry = { start: '', end: '' };
    for (const field of config.fields) {
      entry[field.key] = '';
    }
    if (config.hasHighlights) {
      entry.highlights = [];
    }
    state[type].push(entry);
    renderList(type);
    saveDraft();
    scheduleRender();
    const cards = $('list-' + type).querySelectorAll('.entry-card');
    const last = cards[cards.length - 1];
    const firstInput = last ? last.querySelector('input, textarea') : null;
    if (firstInput) {
      firstInput.focus();
    }
  }

  function setView(mode) {
    const rendered = mode === 'rendered';
    $('rendered-view').hidden = !rendered;
    $('markdown-view').hidden = rendered;
    $('tab-rendered').classList.toggle('active', rendered);
    $('tab-markdown').classList.toggle('active', !rendered);
    $('tab-rendered').setAttribute('aria-selected', String(rendered));
    $('tab-markdown').setAttribute('aria-selected', String(!rendered));
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (error) {
      /* 回退到 execCommand。 */
    }
    const area = document.createElement('textarea');
    area.value = text;
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    let copied = false;
    try {
      copied = document.execCommand('copy');
    } catch (error) {
      copied = false;
    }
    area.remove();
    return copied;
  }

  function downloadFile(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  async function loadSample(showMessage = true) {
    try {
      const response = await fetch('/api/sample', { cache: 'no-store' });
      if (!response.ok) {
        throw new Error('示例资料读取失败');
      }
      state = normalizeState(await response.json());
      fillBasicInputs();
      renderAllLists();
      $('preview-scroll').scrollTop = 0;
      saveDraft();
      scheduleRender();
      if (showMessage) {
        showToast('已载入完整示例');
      }
    } catch (error) {
      showToast('载入示例失败：' + error.message);
    }
  }

  function bindEvents() {
    bindBasicInputs();

    document.querySelectorAll('[data-add]').forEach((button) => {
      button.addEventListener('click', () => addEntry(button.dataset.add));
    });
    $('tab-rendered').addEventListener('click', () => setView('rendered'));
    $('tab-markdown').addEventListener('click', () => setView('markdown'));

    $('load-sample').addEventListener('click', () => loadSample(true));
    $('clear-all').addEventListener('click', () => {
      if (!window.confirm('确定要清空所有已填写的资料吗？')) {
        return;
      }
      state = emptyState();
      fillBasicInputs();
      renderAllLists();
      saveDraft();
      scheduleRender();
      showToast('已清空，可以开始新的简历');
    });

    $('import-btn').addEventListener('click', () => $('import-file').click());
    $('import-file').addEventListener('change', async (event) => {
      const input = event.target;
      const file = input.files && input.files[0];
      if (!file) {
        return;
      }
      try {
        const raw = JSON.parse(await file.text());
        if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
          throw new Error('JSON 顶层需要是一个对象');
        }
        state = normalizeState(raw);
        fillBasicInputs();
        renderAllLists();
        saveDraft();
        scheduleRender();
        showToast('已导入 JSON 资料');
      } catch (error) {
        showToast('导入失败：' + error.message);
      } finally {
        input.value = '';
      }
    });

    $('export-json').addEventListener('click', () => {
      downloadFile('profile.json', JSON.stringify(buildProfile(), null, 2) + '\n', 'application/json;charset=utf-8');
      showToast('已导出 profile.json');
    });

    $('copy-md').addEventListener('click', async () => {
      if (!hasValidResult) {
        return;
      }
      const copied = await copyText(latestMarkdown);
      showToast(copied ? 'Markdown 已复制到剪贴板' : '复制失败，请在“Markdown 源码”中手动复制');
    });

    $('download-md').addEventListener('click', () => {
      if (!hasValidResult) {
        return;
      }
      downloadFile('resume.md', latestMarkdown, 'text/markdown;charset=utf-8');
      showToast('已下载 resume.md');
    });
  }

  async function init() {
    bindEvents();
    if (window.history && 'scrollRestoration' in window.history) {
      window.history.scrollRestoration = 'manual';
    }

    let initial = null;
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        initial = JSON.parse(saved);
      }
    } catch (error) {
      initial = null;
    }

    if (initial === null) {
      try {
        const response = await fetch('/api/sample', { cache: 'no-store' });
        if (response.ok) {
          initial = await response.json();
        }
      } catch (error) {
        initial = null;
      }
    }

    state = normalizeState(initial);
    fillBasicInputs();
    renderAllLists();
    saveDraft();
    await renderNow();
    window.scrollTo(0, 0);
    window.requestAnimationFrame(() => {
      if (hasValidResult) {
        $('preview-scroll').scrollTop = 0;
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
