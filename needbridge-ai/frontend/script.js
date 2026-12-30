const $ = id => document.getElementById(id);
function el(tag, text = "", cls = "") {
  const n = document.createElement(tag);
  n.textContent = text; n.className = cls;
  return n;
}
async function api(url, method = "GET", body) {
  const res = await fetch(url, {method, headers: {"Content-Type": "application/json"}, body: body && JSON.stringify(body)});
  if (res.status === 401) location.href = "/login";
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}
const tags = r => el("span", r.category_label, "tag " + r.category);
function details(r) {
  const box = el("div"), steps = el("ol", "", "steps"), bar = el("progress");
  bar.max = 1; bar.value = r.confidence;
  steps.append(...r.next_steps.map(s => el("li", s)));
  box.append(tags(r), el("small", ` Confidence ${Math.round(r.confidence * 100)}%`), bar,
    el("h3", r.recommendation, "advice"), el("h4", "Your action plan"), steps);
  if (r.department) box.append(el("p", "📍 Where to go: " + r.department, "where"));
  return box;
}
function view() {
  const page = location.hash.slice(1) || "dashboard";
  document.querySelectorAll(".view").forEach(n => n.hidden = !n.classList.contains(page));
  $("result").hidden = true;
  load();
}
async function load() {
  const rows = await api("/history");
  const today = rows.filter(r => new Date(r.created.replace(" ", "T") + "Z").toDateString() === new Date().toDateString());
  const average = rows.length ? Math.round(100 * rows.reduce((t, r) => t + r.confidence, 0) / rows.length) + "%" : "–";
  $("stats").replaceChildren(...[["📊 Total analyzed", rows.length], ["📅 Analyzed today", today.length],
    ["🧭 Categories used", new Set(rows.map(r => r.category).filter(c => c !== "unsure")).size], ["🎯 Average confidence", average]].map(([name, n]) => {
      const c = el("div", name, "card stat"); c.append(el("strong", n)); return c;
    }));
  const shown = location.hash === "#history" ? rows : rows.slice(0, 5);
  $("list").replaceChildren(...shown.map(r => {
    const d = el("details");
    const date = new Date(r.created.replace(" ", "T") + "Z").toLocaleDateString();
    d.append(el("summary", `${r.text} · ${r.category_label} · ${date} · View details`), details(r));
    return d;
  }));
  if (!rows.length) $("list").textContent = "No analyses yet.";
}
$("cats").append(...[["🎓 Education Support", "Scholarships, exams, admissions"], ["🏥 Healthcare Services", "Symptoms, hospitals, appointments"],
  ["🏛️ Public Services", "Roads, water, street lights"], ["📄 Document Guidance", "IDs and certificates"],
  ["💳 Billing and Payments", "Bills, refunds, failed payments"], ["🛡️ Digital Safety", "Scams, hacking, harassment"]].map(([t, d]) => {
    const c = el("div", "", "card"); c.append(el("h3", t), el("p", d)); return c;
  }));
$("go").onclick = async () => {
  $("msg").textContent = ""; $("result").hidden = true;
  $("go").disabled = true; $("go").textContent = "⏳ Analyzing…";
  try {
    const r = await api("/analyze", "POST", {text: $("text").value});
    $("result").replaceChildren(details(r)); $("result").hidden = false;
    await load();
    $("result").scrollIntoView({behavior: "smooth"});
  } catch (e) { $("msg").textContent = e.message; }
  $("go").disabled = false; $("go").textContent = "Analyze Problem →";
};
$("clear").onclick = async () => {
  if (!$("clear").dataset.sure) { $("clear").dataset.sure = 1; $("clear").textContent = "Click again to confirm"; return; }
  await api("/history", "DELETE");
  delete $("clear").dataset.sure; $("clear").textContent = "Clear history";
  load();
};
$("logout").onclick = async e => { e.preventDefault(); await api("/api/logout", "POST"); location.href = "/login"; };
api("/api/me").then(u => {
  $("welcome").textContent = `Welcome, ${u.name} 👋`;
  $("avatar").textContent = u.name[0].toUpperCase();
  $("who").textContent = `${u.name} · ${u.email}`;
});
$("date").textContent = new Date().toDateString();
window.onhashchange = view;
view();
