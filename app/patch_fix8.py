#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ux-fix 8/10: no English remnants in localized UI (dashboard).
- add missing i18n keys (tasks/billing tabs, My tasks heading, task filters,
  agent-workspace button, placeholders, tasks_note) to all 10 dashboard dicts
- wire them in applyI18n; include billing in the tab label loop
- drop the self-referencing duplicate workspace button in the topbar
"""
import io, re

p = 'dashboard.html'
s = io.open(p, encoding='utf-8').read()

KEYS = {
 'en': "tasks: 'Tasks', billing: 'Billing', tasks_h: 'My tasks', tasks_note: 'Every task you launch from any feature center — status, cost and deliverables in one place.', tf_all: 'All', tf_running: 'Running', tf_completed: 'Completed', tf_failed: 'Failed', tf_cancelled: 'Cancelled', agents_ws: '🤖 Agent Workspace', filter_model: 'Filter by model…', key_label: 'Label, e.g. My OpenRouter',",
 'zh': "tasks: '任务', billing: '充值订阅', tasks_h: '我的任务', tasks_note: '你在各功能中心发起的每个任务——状态、费用和交付成果都在这里。', tf_all: '全部', tf_running: '执行中', tf_completed: '已完成', tf_failed: '失败', tf_cancelled: '已取消', agents_ws: '🤖 智能体工作台', filter_model: '按模型筛选…', key_label: '名称，例如：我的 OpenRouter',",
 'es': "tasks: 'Tareas', billing: 'Pagos', tasks_h: 'Mis tareas', tasks_note: 'Cada tarea que lances desde cualquier centro — estado, coste y entregables en un solo lugar.', tf_all: 'Todas', tf_running: 'En curso', tf_completed: 'Completadas', tf_failed: 'Fallidas', tf_cancelled: 'Canceladas', agents_ws: '🤖 Espacio de agentes', filter_model: 'Filtrar por modelo…', key_label: 'Etiqueta, p. ej. Mi OpenRouter',",
 'fr': "tasks: 'Tâches', billing: 'Paiement', tasks_h: 'Mes tâches', tasks_note: 'Chaque tâche lancée depuis un centre — statut, coût et livrables au même endroit.', tf_all: 'Toutes', tf_running: 'En cours', tf_completed: 'Terminées', tf_failed: 'Échouées', tf_cancelled: 'Annulées', agents_ws: '🤖 Espace agents', filter_model: 'Filtrer par modèle…', key_label: 'Libellé, ex. Mon OpenRouter',",
 'de': "tasks: 'Aufgaben', billing: 'Abrechnung', tasks_h: 'Meine Aufgaben', tasks_note: 'Jede Aufgabe aus einem Funktionsbereich — Status, Kosten und Ergebnisse an einem Ort.', tf_all: 'Alle', tf_running: 'Laufend', tf_completed: 'Abgeschlossen', tf_failed: 'Fehlgeschlagen', tf_cancelled: 'Abgebrochen', agents_ws: '🤖 Agent-Arbeitsbereich', filter_model: 'Nach Modell filtern…', key_label: 'Bezeichnung, z. B. Mein OpenRouter',",
 'ja': "tasks: 'タスク', billing: '決済', tasks_h: 'マイタスク', tasks_note: '各機能センターから開始したタスク — 状態・費用・成果物をここで一括確認できます。', tf_all: 'すべて', tf_running: '実行中', tf_completed: '完了', tf_failed: '失敗', tf_cancelled: 'キャンセル', agents_ws: '🤖 エージェントワークスペース', filter_model: 'モデルで絞り込み…', key_label: 'ラベル（例：My OpenRouter）',",
 'ko': "tasks: '작업', billing: '결제', tasks_h: '내 작업', tasks_note: '각 기능 센터에서 시작한 모든 작업 — 상태, 비용, 결과물을 한곳에서 확인하세요.', tf_all: '전체', tf_running: '실행 중', tf_completed: '완료', tf_failed: '실패', tf_cancelled: '취소됨', agents_ws: '🤖 에이전트 작업 공간', filter_model: '모델로 필터…', key_label: '레이블(예: My OpenRouter)',",
 'pt': "tasks: 'Tarefas', billing: 'Faturamento', tasks_h: 'Minhas tarefas', tasks_note: 'Cada tarefa iniciada em qualquer centro — status, custo e entregas em um só lugar.', tf_all: 'Todas', tf_running: 'Em execução', tf_completed: 'Concluídas', tf_failed: 'Falhas', tf_cancelled: 'Canceladas', agents_ws: '🤖 Área de agentes', filter_model: 'Filtrar por modelo…', key_label: 'Rótulo, ex. Meu OpenRouter',",
 'ru': "tasks: 'Задачи', billing: 'Оплата', tasks_h: 'Мои задачи', tasks_note: 'Каждая задача из любого центра — статус, стоимость и результаты в одном месте.', tf_all: 'Все', tf_running: 'Выполняется', tf_completed: 'Завершено', tf_failed: 'С ошибкой', tf_cancelled: 'Отменено', agents_ws: '🤖 Пространство агентов', filter_model: 'Фильтр по модели…', key_label: 'Название, напр. Мой OpenRouter',",
 'ar': "tasks: 'المهام', billing: 'الفوترة', tasks_h: 'مهامي', tasks_note: 'كل مهمة تبدأها من أي مركز — الحالة والتكلفة والمخرجات في مكان واحد.', tf_all: 'الكل', tf_running: 'قيد التشغيل', tf_completed: 'مكتملة', tf_failed: 'فاشلة', tf_cancelled: 'ملغاة', agents_ws: '🤖 مساحة الوكلاء', filter_model: 'تصفية حسب النموذج…', key_label: 'تسمية، مثال: OpenRouter الخاص بي',",
}

# 1) insert keys before each lang dict's closing "  },"
lines = s.split('\n')
out = []
cur = None
inserted = set()
for ln in lines:
    m = re.match(r'^  ([a-z]{2}): \{$', ln)
    if m:
        cur = m.group(1)
    if cur and ln == '  },' and cur in KEYS and cur not in inserted:
        out.append('    ' + KEYS[cur])
        inserted.add(cur)
        cur = None
    out.append(ln)
s = '\n'.join(out)
missing = set(KEYS) - inserted
if missing:
    raise SystemExit('dict close not found for: %s' % missing)

# 2) tabs loop: include billing
old_tabs = "var tabs = [['overview', 'overview'], ['balance', 'balance'], ['usage', 'usage'], ['tasks', 'tasks'], ['assets', 'assets'], ['history', 'history'], ['keys', 'keys'], ['settings', 'settings']];"
new_tabs = "var tabs = [['overview', 'overview'], ['balance', 'balance'], ['usage', 'usage'], ['tasks', 'tasks'], ['assets', 'assets'], ['history', 'history'], ['billing', 'billing'], ['keys', 'keys'], ['settings', 'settings']];"
assert old_tabs in s
s = s.replace(old_tabs, new_tabs)

# 3) applyI18n: label tasks heading/note/filters/agents button/placeholders
anchor = "  $('kBal').textContent = t('byok_k'); $('kMonth').textContent = t('month_k');"
assert anchor in s
addition = (
  "  $('hTasks').textContent = t('tasks_h'); $('tasksNote').textContent = t('tasks_note');\n"
  "  var TFMAP = { all: 'tf_all', running: 'tf_running', completed: 'tf_completed', failed: 'tf_failed', cancelled: 'tf_cancelled' };\n"
  "  document.querySelectorAll('#taskFilters [data-f]').forEach(function (b) { b.textContent = t(TFMAP[b.getAttribute('data-f')]); });\n"
  "  var umA = $('umAgents'); if (umA) umA.textContent = t('agents_ws');\n"
  "  var fm = $('fModel'); if (fm) fm.placeholder = t('filter_model');\n"
  "  var kl = $('kLabel'); if (kl) kl.placeholder = t('key_label');\n"
)
s = s.replace(anchor, addition + anchor)

# 4) topbar: drop self-referencing duplicate workspace button; give agents button an id
s = s.replace('      <a class="homebtn" href="dashboard.html" style="text-decoration:none">工作台</a>\n', '')
s = s.replace('<button onclick="location.href=\'./agents.html\'">🤖 Agent Workspace</button>',
              '<button id="umAgents" onclick="location.href=\'./agents.html\'">🤖 Agent Workspace</button>')

io.open(p, 'w', encoding='utf-8').write(s)
print('dashboard patched; keys inserted for', len(inserted), 'langs')
