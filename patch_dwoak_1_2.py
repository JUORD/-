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
        if (confirm('هل تريد حذف هذا السجل؟')) {
          state.logs = state.logs.filter(item => String(item.id) !== String(id));
          saveState();
          render();
        }
      }
      if (action === 'clear-logs') {
        if (state.logs.length && confirm('هل تريد حذف سجل الجرعات بالكامل؟ لا يمكن التراجع عن هذا الإجراء.')) {
          state.logs = [];
          saveState();
          render();
        }
      }"""
if old_actions not in source:
    raise SystemExit("Delegated click handler block not found")
source = source.replace(old_actions, new_actions, 1)

html.write_text(source, encoding="utf-8")
print("DWOAK 1.2 UI patch applied.")
