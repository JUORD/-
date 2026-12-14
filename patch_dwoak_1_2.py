from pathlib import Path

html = Path("DWOAK/app/src/main/assets/www/index.html")
source = html.read_text(encoding="utf-8")

css_anchor = "</style>"
css_patch = """
html, body { width:100%; max-width:100%; overflow-x:hidden !important; }
body { position:relative; }
.container, header, .tabs, .sound-picker-wrap { width:100%; max-width:100%; min-width:0; }
.card, .card-head, .med-title-wrap { min-width:0; }
.med-title-wrap { flex:1 1 auto; }
.med-title-wrap > div:last-child { min-width:0; overflow-wrap:anywhere; word-break:break-word; }
.badge { max-width:48%; white-space:normal; overflow-wrap:anywhere; }
.log-toolbar { display:flex; justify-content:flex-start; margin-bottom:12px; }
.log-delete-btn {
  border:1px solid #fecaca; background:#fff1f2; color:#b91c1c;
  border-radius:10px; padding:8px 11px; font-weight:700; font-size:.82rem;
  cursor:pointer; flex-shrink:0;
}
.log-card-actions { display:flex; align-items:center; gap:8px; }
"""
if css_anchor not in source:
    raise SystemExit("CSS insertion point not found")
source = source.replace(css_anchor, css_patch + "\n" + css_anchor, 1)

old_log = """      container.innerHTML = state.logs.map(l => `
        <div class="card">
          <div class="card-head">
            <div class="med-title-wrap">
              <div class="med-avatar" style="background:var(--ok-bg);color:var(--ok);">${ICONS.check}</div>
              <div>
                <h3 class="med-name">${l.medName}</h3>
                <p class="med-dose">${l.dose || 'جرعة مسجلة'}</p>
              </div>
            </div>
            <span class="badge badge-ok">${formatTime12(l.time)}</span>
          </div>
        </div>
      `).join('');"""
new_log = """      container.innerHTML = `
        <div class="log-toolbar">
          <button class="log-delete-btn" type="button" data-action="clear-logs">حذف كل السجل</button>
        </div>
        ` + state.logs.map(l => `
        <div class="card">
          <div class="card-head">
            <div class="med-title-wrap">
              <div class="med-avatar" style="background:var(--ok-bg);color:var(--ok);">${ICONS.check}</div>
              <div>
                <h3 class="med-name">${l.medName}</h3>
                <p class="med-dose">${l.dose || 'جرعة مسجلة'}</p>
              </div>
            </div>
            <div class="log-card-actions">
              <span class="badge badge-ok">${formatTime12(l.time)}</span>
              <button class="log-delete-btn" type="button" data-action="delete-log" data-id="${l.id}" aria-label="حذف السجل">حذف</button>
            </div>
          </div>
        </div>
      `).join('');"""
if old_log not in source:
    raise SystemExit("History rendering block not found")
source = source.replace(old_log, new_log, 1)

old_actions = """      if (action === 'take') takeDose(id);
      if (action === 'delete') deleteMed(id);"""
new_actions = """      if (action === 'take') takeDose(id);
      if (action === 'delete') deleteMed(id);
      if (action === 'delete-log') {
        // Delete directly: native confirm() is not reliably supported by this WebView.
        state.logs = state.logs.filter(item => String(item.id) !== String(id));
        saveState();
        render();
      }
      if (action === 'clear-logs') {
        if (!state.logs.length) return;
        const overlay = document.createElement('div');
        overlay.style.cssText = 'position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:20px;';
        overlay.innerHTML = '<div style="width:100%;max-width:320px;background:var(--card,#fff);color:var(--text,#222);border-radius:18px;padding:20px;box-shadow:0 12px 40px rgba(0,0,0,.25);text-align:center"><p style="margin:0 0 18px;font-weight:700">هل تريد حذف سجل الجرعات بالكامل؟</p><div style="display:flex;gap:10px"><button type="button" data-confirm-cancel style="flex:1;padding:11px;border:0;border-radius:10px">إلغاء</button><button type="button" data-confirm-delete style="flex:1;padding:11px;border:0;border-radius:10px;background:#dc2626;color:white">حذف الكل</button></div></div>';
        document.body.appendChild(overlay);
        overlay.addEventListener('click', (event) => {
          if (event.target.closest('[data-confirm-cancel]') || event.target === overlay) {
            overlay.remove();
          } else if (event.target.closest('[data-confirm-delete]')) {
            state.logs = [];
            saveState();
            overlay.remove();
            render();
          }
        });
      }"""
if old_actions not in source:
    raise SystemExit("Delegated click handler block not found")
source = source.replace(old_actions, new_actions, 1)

html.write_text(source, encoding="utf-8")
print("DWOAK 1.2 UI patch applied.")
