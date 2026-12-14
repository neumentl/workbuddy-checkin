# -*- coding: utf-8 -*-
import sys

p = r"D:\fuckbuddy\workbuddy-checkin-live\worker.js"
s = open(p, encoding="utf-8").read()
orig_len = len(s)

def rm_between(start, end, name):
    global s
    c = s.count(start)
    assert c == 1, ("start not unique", name, start, c)
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + s[j:]

# 1. Qoder 模块整块
rm_between("var Qoder = (() => {", "function kvScope(kv, prefix) {", "Qoder module")

# 2. qoderEnv 函数
rm_between("function qoderEnv(env) {", "function json(data, status = 200) {", "qoderEnv")

# 3. balancesOf 里 qoder try/catch 块
q = "probePlatform(Qoder, qoderEnv(env))"
assert s.count(q) == 1, q
p3 = s.index(q)
start_i = s.rindex("  try {", 0, p3)
end_anchor = "    out.platforms.qoder = { error: String(e && e.message || e) };\n  }\n"
j3 = s.index(end_anchor, p3) + len(end_anchor)
s = s[:start_i] + s[j3:]

# 4. runAll / snapshotHistory 里的 ["qoder", Qoder, qoderEnv(env)] 行（两处一致，全局删除）
s = s.replace('    ["qoder", Qoder, qoderEnv(env)]\n', '')

# 5. PLATFORM_LABEL
s = s.replace('{ trae: "Trae", wb: "WorkBuddy", qoder: "Qoder" }', '{ trae: "Trae", wb: "WorkBuddy" }')

# 6. 后端 for...of 数组
s = s.replace('["trae", "wb", "qoder"]', '["trae", "wb"]')

# 7. 前端数组
s = s.replace("['trae','wb','qoder']", "['trae','wb']")

# 8. state.data / bal 对象
s = s.replace('data:{ trae:null, wb:null, qoder:null }', 'data:{ trae:null, wb:null }')
s = s.replace('state.data = { trae:null, wb:null, qoder:null }', 'state.data = { trae:null, wb:null }')
s = s.replace('var bal = { trae:null, wb:null, qoder:null }', 'var bal = { trae:null, wb:null }')

# 9. TREND_LABEL / TREND_COLOR / BAL_NAME
s = s.replace("{ trae:'Trae', wb:'WorkBuddy', qoder:'Qoder' }", "{ trae:'Trae', wb:'WorkBuddy' }")
s = s.replace("{ trae:'#2fd07e', wb:'#5b9cff', qoder:'#c58bff' }", "{ trae:'#2fd07e', wb:'#5b9cff' }")

# 10. title
s = s.replace(' + Qoder</title>', '</title>')

# 11. tab 按钮
s = s.replace('      <button class="tab" data-tab="qoder">Qoder <b id="cntQoder">0</b></button>\n', '')

# 12. panel-qoder HTML 块
rm_between('    <section class="panel" id="panel-qoder" hidden>', '    </section>\n  </div>\n', 'panel-qoder')

# 13. tagQoder + msgQoder
rm_between('function tagQoder(a, now){', 'function api(path, opts){', 'tagQoder/msgQoder')

# 14. renderQoder
rm_between('function renderQoder(d){', 'function labCellHtml(p, id, label, extra){', 'renderQoder')

# 15. API_URL qoder 键
s = s.replace(", qoder:'/qoder/api/list'", "")
s = s.replace(", qoder:'/qoder/api/run?force=1'", "")
s = s.replace(", qoder:'/qoder/api/rename'", "")
s = s.replace(", qoder:'/qoder/api/remove'", "")
s = s.replace(", qoder:'Qoder'", "")

# 16. renderBal sub 行（重写为真实中文）
needle = "(k === 'qoder' ? "
i = s.index(needle)
ls = s.rindex('\n', 0, i) + 1
le = s.index('\n', i)
s = s[:ls] + "    var sub = p.error ? '接口报错' : '合计剩余';\n" + s[le:]

# 17. bindQoderAdd 块
rm_between('/* ---------------- Qoder ', "$('#loginbtn').onclick", 'bindQoderAdd')

# 18. demo qoder 行 + wb 行去逗号
i = s.index('          qoder: { results: [{ label: "')
j = s.index('\n', i) + 1
k = s.rindex('},\n', 0, i)
s = s[:k] + '}\n' + s[j:]

# 19. 路由
s = s.replace('if (path === "/trae" || path === "/wb" || path === "/qoder") return Response.redirect(url.origin + "/", 302);',
              'if (path === "/trae" || path === "/wb") return Response.redirect(url.origin + "/", 302);')
rm_between('      if (path.startsWith("/qoder/")) {', '      return json({ error: "not found" }, 404);', 'qoder route')

# 20. 通知幂等：替换 runAll
NEW_RUNALL = '''function allDoneToday(result) {
  const okStates = ["checked", "already", "skipped"];
  let total = 0;
  for (const k of ["trae", "wb"]) {
    const d = result[k];
    if (!d) continue;
    if (d.error) return false;
    const rs = Array.isArray(d.results) ? d.results : [];
    if (!rs.length) return false;
    for (const r of rs) {
      total++;
      if (!okStates.includes(r.state)) return false;
    }
  }
  return total > 0;
}
__name(allDoneToday, "allDoneToday");
__name2(allDoneToday, "allDoneToday");
async function runAll(env, origin, force) {
  if (!force) {
    const doneKey = "daydone:" + bjDateKey(Date.now());
    if (env.KV) {
      const done = await env.KV.get(doneKey).catch(() => null);
      if (done) {
        return { at: new Date(Date.now() + 8 * 36e5).toISOString().replace("Z", " +08:00"), daydone: true, skipped: true };
      }
    }
  }
  const out = {};
  for (const [key, mod, e] of [
    ["trae", Trae, traeEnv(env)],
    ["wb", WorkBuddy, wbEnv(env)]
  ]) {
    try {
      out[key] = await runPlatform(mod, e, origin, force);
    } catch (err) {
      out[key] = { error: err.message || String(err) };
    }
  }
  const result = {
    at: new Date(Date.now() + 8 * 36e5).toISOString().replace("Z", " +08:00"),
    ...out
  };
  if (!force && allDoneToday(result)) {
    result.notifySkipped = true;
    result.daydone = true;
    if (env.KV) await env.KV.put("daydone:" + bjDateKey(Date.now()), "1").catch(() => null);
  } else {
    try {
      const n = await notifyRun(env, result);
      if (n && n.errors) result.notifyError = n.errors;
    } catch (err) {
      result.notifyError = [String(err.message || err)];
    }
  }
  await recordNotifyStatus(env, result);
  return result;
}
__name(runAll, "runAll");
__name2(runAll, "runAll");
'''
start = s.index("async function runAll(env, origin, force) {")
end_anchor = '__name2(runAll, "runAll");\n'
j = s.index(end_anchor, start) + len(end_anchor)
s = s[:start] + NEW_RUNALL + s[j:]

open(p, "w", encoding="utf-8").write(s)
print("OK: %d -> %d bytes" % (orig_len, len(s)))
