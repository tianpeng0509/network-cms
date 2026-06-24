/* ---------- Frontend ---------- */
function toggleCard(el) {
    el.classList.toggle('active');
}

function switchTab(vendor, btn) {
    document.querySelectorAll('.vendor-section').forEach(s => s.style.display = 'none');
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById('tab-' + vendor).style.display = 'block';
    btn.classList.add('active');
}

/* ---------- Admin ---------- */

/* Nav management - Drag & Drop */
let dragSrcId = null;

function initDragSort() {
    const list = document.getElementById('navList');
    if (!list) return;
    const items = list.querySelectorAll('.nav-item-row');
    items.forEach(item => {
        item.setAttribute('draggable', 'true');
        item.addEventListener('dragstart', handleDragStart);
        item.addEventListener('dragenter', handleDragEnter);
        item.addEventListener('dragover', handleDragOver);
        item.addEventListener('dragleave', handleDragLeave);
        item.addEventListener('drop', handleDrop);
        item.addEventListener('dragend', handleDragEnd);
    });
}

function handleDragStart(e) {
    dragSrcId = this.dataset.id;
    this.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
}

function handleDragOver(e) {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
}

function handleDragEnter(e) {
    e.preventDefault();
    if (this.dataset.id !== dragSrcId) {
        this.classList.add('drag-over');
    }
}

function handleDragLeave(e) {
    this.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    this.classList.remove('drag-over');
    if (this.dataset.id === dragSrcId) return;
    const list = document.getElementById('navList');
    const srcItem = document.querySelector(`.nav-item-row[data-id="${dragSrcId}"]`);
    const allItems = [...list.querySelectorAll('.nav-item-row')];
    const srcIdx = allItems.indexOf(srcItem);
    const dstIdx = allItems.indexOf(this);
    if (srcIdx < dstIdx) {
        this.parentNode.insertBefore(srcItem, this.nextSibling);
    } else {
        this.parentNode.insertBefore(srcItem, this);
    }
    saveNavOrder();
}

function handleDragEnd(e) {
    this.classList.remove('dragging');
    document.querySelectorAll('.nav-item-row').forEach(el => el.classList.remove('drag-over'));
}

function saveNavOrder() {
    const list = document.getElementById('navList');
    const items = list.querySelectorAll('.nav-item-row');
    const order = [];
    items.forEach((item, idx) => {
        order.push({ id: parseInt(item.dataset.id), order: idx });
    });
    fetch('/admin/nav/reorder', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: order })
    });
}

function addNav() {
    const title = prompt('请输入导航名称：');
    if (!title) return;
    fetch('/admin/nav/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title, url: '/' })
    }).then(r => r.json()).then(data => {
        if (data.success) location.reload();
    });
}

function updateNav(id) {
    const row = document.querySelector(`.nav-item-row[data-id="${id}"]`);
    const title = row.querySelector('.nav-title-input').value;
    const url = row.querySelector('.nav-url-input').value;
    fetch(`/admin/nav/update/${id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title, url: url })
    }).then(r => r.json()).then(data => {
        if (data.success) {
            const btn = row.querySelector('.btn-save');
            btn.textContent = '已保存';
            setTimeout(() => btn.textContent = '保存', 1500);
        }
    });
}

function deleteNav(id) {
    if (!confirm('确定删除此导航项？')) return;
    fetch(`/admin/nav/delete/${id}`, { method: 'DELETE' })
        .then(r => r.json()).then(data => {
            if (data.success) location.reload();
        });
}

document.addEventListener('DOMContentLoaded', initDragSort);

/* ---------- Rich Text Editor ---------- */
function editorCmd(cmd, value) {
    document.execCommand(cmd, false, value || null);
    document.getElementById('richEditor').focus();
}

function insertImage() {
    document.getElementById('imageInput').click();
}

function uploadImage(input) {
    const file = input.files[0];
    if (!file) return;
    const form = new FormData();
    form.append('file', file);
    fetch('/admin/upload/image', { method: 'POST', body: form })
        .then(r => r.json()).then(data => {
            if (data.success) {
                editorCmd('insertImage', data.url);
            } else {
                alert(data.error || '上传失败');
            }
            input.value = '';
        });
}

function insertLink() {
    const url = prompt('请输入链接地址：', 'https://');
    if (!url) return;
    const text = prompt('请输入链接文字：', '点击访问');
    if (!text) return;
    const sel = window.getSelection();
    if (sel.toString()) {
        editorCmd('createLink', url);
    } else {
        const ed = document.getElementById('richEditor');
        const a = document.createElement('a');
        a.href = url;
        a.target = '_blank';
        a.textContent = text;
        ed.focus();
        document.execCommand('insertHTML', false, a.outerHTML);
    }
}

function insertFileLink() {
    document.getElementById('fileInput').click();
}

function uploadFile(input) {
    const file = input.files[0];
    if (!file) return;
    const form = new FormData();
    form.append('file', file);
    fetch('/admin/upload/file', { method: 'POST', body: form })
        .then(r => r.json()).then(data => {
            if (data.success) {
                const ed = document.getElementById('richEditor');
                const a = document.createElement('a');
                a.href = data.url;
                a.target = '_blank';
                a.textContent = data.filename;
                ed.focus();
                document.execCommand('insertHTML', false, a.outerHTML);
            } else {
                alert(data.error || '上传失败');
            }
            input.value = '';
        });
}

/* Page management */
function editPage(id) {
    document.getElementById('editPageId').value = id;
    document.getElementById('editorTitle').textContent = '编辑页面';
    document.getElementById('editPageTitle').value = '';
    document.getElementById('editPageLayout').value = 'single';
    document.getElementById('richEditor').innerHTML = '';
    document.getElementById('pageEditor').classList.add('active');
    fetch(`/page/${id}`).then(r => r.text()).then(html => {
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, 'text/html');
        const article = doc.querySelector('.page-content');
        const contentBody = doc.querySelector('.content-body');
        const h1 = doc.querySelector('.page-content h1');
        document.getElementById('editPageTitle').value = h1 ? h1.textContent : '';
        if (article) {
            const layoutClass = Array.from(article.classList).find(function(c) { return c.indexOf('layout-') === 0; });
            if (layoutClass) {
                document.getElementById('editPageLayout').value = layoutClass.replace('layout-', '');
            }
        }
        if (contentBody) {
            document.getElementById('richEditor').innerHTML = contentBody.innerHTML;
        }
    });
}

function savePage() {
    const id = document.getElementById('editPageId').value;
    const title = document.getElementById('editPageTitle').value;
    const content = document.getElementById('richEditor').innerHTML;
    const layout = document.getElementById('editPageLayout').value;
    fetch(`/admin/page/save/${id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title, content: content, layout: layout })
    }).then(r => r.json()).then(data => {
        if (data.success) { closeEditor(); location.reload(); }
    });
}

function createPage() {
    const title = prompt('请输入页面标题：');
    if (!title) return;
    fetch('/admin/page/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title })
    }).then(r => r.json()).then(data => {
        if (data.success) {
            editPage(data.id);
        }
    });
}

function deletePage(id) {
    if (!confirm('确定删除此页面？关联的导航项也将被删除。')) return;
    fetch(`/admin/page/delete/${id}`, { method: 'DELETE' })
        .then(r => r.json()).then(data => {
            if (data.success) location.reload();
        });
}

function closeEditor() {
    document.getElementById('pageEditor').classList.remove('active');
    document.getElementById('richEditor').innerHTML = '';
}

/* Case management - Rich Text Editor */
function caseEditorCmd(cmd, value) {
    document.execCommand(cmd, false, value || null);
    document.getElementById('caseRichEditor').focus();
}

function caseInsertImage() {
    document.getElementById('caseImageInput').click();
}

function caseUploadImage(input) {
    const file = input.files[0];
    if (!file) return;
    const form = new FormData();
    form.append('file', file);
    fetch('/admin/upload/image', { method: 'POST', body: form })
        .then(r => r.json()).then(data => {
            if (data.success) {
                caseEditorCmd('insertImage', data.url);
            } else {
                alert(data.error || '上传失败');
            }
            input.value = '';
        });
}

function caseInsertLink() {
    const url = prompt('请输入链接地址：', 'https://');
    if (!url) return;
    const text = prompt('请输入链接文字：', '点击访问');
    if (!text) return;
    const sel = window.getSelection();
    if (sel.toString()) {
        caseEditorCmd('createLink', url);
    } else {
        const ed = document.getElementById('caseRichEditor');
        const a = document.createElement('a');
        a.href = url;
        a.target = '_blank';
        a.textContent = text;
        ed.focus();
        document.execCommand('insertHTML', false, a.outerHTML);
    }
}

function caseInsertFileLink() {
    document.getElementById('caseFileInput').click();
}

function caseUploadFile(input) {
    const file = input.files[0];
    if (!file) return;
    const form = new FormData();
    form.append('file', file);
    fetch('/admin/upload/file', { method: 'POST', body: form })
        .then(r => r.json()).then(data => {
            if (data.success) {
                const ed = document.getElementById('caseRichEditor');
                const a = document.createElement('a');
                a.href = data.url;
                a.target = '_blank';
                a.textContent = data.filename;
                ed.focus();
                document.execCommand('insertHTML', false, a.outerHTML);
            } else {
                alert(data.error || '上传失败');
            }
            input.value = '';
        });
}

function addCase() {
    document.getElementById('editCaseId').value = '';
    document.getElementById('caseEditorTitle').textContent = '添加案例/故障';
    document.getElementById('caseTitle').value = '';
    document.getElementById('caseSummary').value = '';
    document.getElementById('caseRichEditor').innerHTML = '';
    document.getElementById('caseCategory').value = 'case';
    document.getElementById('caseVendor').value = '华为';
    document.getElementById('caseEditor').classList.add('active');
}

function editCase(id) {
    document.getElementById('editCaseId').value = id;
    document.getElementById('caseEditorTitle').textContent = '编辑案例/故障';
    document.getElementById('caseTitle').value = '';
    document.getElementById('caseSummary').value = '';
    document.getElementById('caseRichEditor').innerHTML = '';
    document.getElementById('caseEditor').classList.add('active');
    fetch('/admin/case/get/' + id).then(function(r) { return r.json(); }).then(function(data) {
        document.getElementById('caseTitle').value = data.title;
        document.getElementById('caseSummary').value = data.summary;
        document.getElementById('caseRichEditor').innerHTML = data.content;
        document.getElementById('caseCategory').value = data.category;
        document.getElementById('caseVendor').value = data.vendor;
    });
}

function saveCase() {
    const id = document.getElementById('editCaseId').value;
    const title = document.getElementById('caseTitle').value;
    const summary = document.getElementById('caseSummary').value;
    const content = document.getElementById('caseRichEditor').innerHTML;
    const category = document.getElementById('caseCategory').value;
    const vendor = document.getElementById('caseVendor').value;
    if (!title) return alert('请输入标题');
    const url = id ? '/admin/case/update/' + id : '/admin/case/add';
    fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, summary, content, category, vendor })
    }).then(r => r.json()).then(data => {
        if (data.success) { closeCaseEditor(); location.reload(); }
    });
}

function deleteCase(id) {
    if (!confirm('确定删除此案例/故障？')) return;
    fetch(`/admin/case/delete/${id}`, { method: 'DELETE' })
        .then(r => r.json()).then(data => {
            if (data.success) location.reload();
        });
}

function closeCaseEditor() {
    document.getElementById('caseEditor').classList.remove('active');
    document.getElementById('editCaseId').value = '';
    document.getElementById('caseRichEditor').innerHTML = '';
}

/* ---------- Auto-save ---------- */
function debounce(fn, delay) {
    let timer = null;
    return function (...args) {
        clearTimeout(timer);
        timer = setTimeout(() => fn.apply(this, args), delay);
    };
}

function setSaveStatus(editor, status) {
    const id = editor === 'page' ? 'pageSaveStatus' : 'caseSaveStatus';
    const el = document.getElementById(id);
    if (!el) return;
    const msgs = { saving: '自动保存中…', saved: '已保存', error: '保存失败' };
    el.textContent = msgs[status] || '';
    el.className = 'save-status' + (status === 'saving' ? ' saving' : status === 'saved' ? ' saved' : status === 'error' ? ' error' : '');
    if (status === 'saved') {
        setTimeout(() => { if (el.textContent === '已保存') { el.textContent = ''; el.className = 'save-status'; } }, 2500);
    }
}

function doAutoSavePage() {
    const id = document.getElementById('editPageId').value;
    const modal = document.getElementById('pageEditor');
    if (!id || !modal.classList.contains('active')) return;
    const title = document.getElementById('editPageTitle').value;
    const content = document.getElementById('richEditor').innerHTML;
    const layout = document.getElementById('editPageLayout').value;
    setSaveStatus('page', 'saving');
    fetch('/admin/page/save/' + id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title, content: content, layout: layout })
    }).then(r => r.json()).then(data => {
        setSaveStatus('page', data.success ? 'saved' : 'error');
    }).catch(function () { setSaveStatus('page', 'error'); });
}

function doAutoSaveCase() {
    const id = document.getElementById('editCaseId').value;
    const modal = document.getElementById('caseEditor');
    if (!modal.classList.contains('active')) return;
    const title = document.getElementById('caseTitle').value;
    if (!title) return;
    const summary = document.getElementById('caseSummary').value;
    const content = document.getElementById('caseRichEditor').innerHTML;
    const category = document.getElementById('caseCategory').value;
    const vendor = document.getElementById('caseVendor').value;
    setSaveStatus('case', 'saving');
    const url = id ? '/admin/case/update/' + id : '/admin/case/add';
    fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title, summary: summary, content: content, category: category, vendor: vendor })
    }).then(r => r.json()).then(data => {
        if (data.success) {
            if (!id) document.getElementById('editCaseId').value = data.id;
            setSaveStatus('case', 'saved');
        } else {
            setSaveStatus('case', 'error');
        }
    }).catch(function () { setSaveStatus('case', 'error'); });
}

const autoSavePage = debounce(doAutoSavePage, 1500);
const autoSaveCase = debounce(doAutoSaveCase, 1500);

function initAutoSave() {
    const pageEd = document.getElementById('richEditor');
    const pageTitle = document.getElementById('editPageTitle');
    const pageLayout = document.getElementById('editPageLayout');
    if (pageEd) pageEd.addEventListener('input', autoSavePage);
    if (pageTitle) pageTitle.addEventListener('input', autoSavePage);
    if (pageLayout) pageLayout.addEventListener('change', autoSavePage);

    const caseEd = document.getElementById('caseRichEditor');
    const caseTitle = document.getElementById('caseTitle');
    const caseSummary = document.getElementById('caseSummary');
    const caseCat = document.getElementById('caseCategory');
    const caseVendor = document.getElementById('caseVendor');
    if (caseEd) caseEd.addEventListener('input', autoSaveCase);
    if (caseTitle) caseTitle.addEventListener('input', autoSaveCase);
    if (caseSummary) caseSummary.addEventListener('input', autoSaveCase);
    if (caseCat) caseCat.addEventListener('change', autoSaveCase);
    if (caseVendor) caseVendor.addEventListener('change', autoSaveCase);
}

document.addEventListener('DOMContentLoaded', initAutoSave);

/* Close modals on outside click */
window.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('active');
    }
});
