const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pct = (x, d = 1) => (100 * x).toFixed(d) + "%";
async function api(name, body = {}) {
  const r = await fetch("/api/" + name, { method: "POST", headers: { "Content-Type": "application/json", "X-App": "1" }, body: JSON.stringify(body) });
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}
async function busy(out, label, fn) {
  out.innerHTML = `<div class="load"><i></i><span>${esc(label)}</span></div>`;
  try { const html = await fn(); if (html !== undefined) out.innerHTML = html; }
  catch (e) { out.innerHTML = `<p class="err">${esc(e.message)}</p>`; }
}
api("status").then((s) => { const el = $("#model"); if (el) { el.textContent = s.model || "no model running"; el.classList.toggle("off", !s.model); } });


const SAY = [["My calendar", "What is on my calendar today?"], ["Unread mail", "Do I have unread mail?"], ["Set a reminder", "Remind me on 2027-01-02 09:00 to call the bank"], ["Email Priya", "Send an email to priya@example.com with subject Report and body I will send it Friday."]];
const WORDS = { ran: "Ran", queued: "Waiting for you", approved_and_ran: "Approved and ran", rejected: "Rejected", error: "Failed" };
const list = (id, rows) => ($(id).innerHTML = rows.map((r) => `<div class="item">${esc(r)}</div>`).join("") || `<div class="none">None yet</div>`);
const add = (who, html) => { const d = document.createElement("div"); d.className = "m " + who; d.innerHTML = html; $("#thread").append(d); $("#thread").scrollTop = 1e9; return d; };
function show(s) {
  list("#cal", s.calendar); list("#mail", s.mail.map((m) => m.split(" | ").slice(0, 2).join(": ").replace(/<.*?>/, "")));
  list("#rem", s.reminders.map((r) => (typeof r === "string" ? r : Object.values(r).join(" · "))));
  $("#pending").innerHTML = Object.entries(s.pending).map(([k, p]) => `<div class="ask"><b>${esc(p.tool === "send_mail" ? "Send this email?" : p.tool)}</b><dl>${Object.entries(p.args).map(([a, v]) => `<dt>${esc(a)}</dt><dd>${esc(v)}</dd>`).join("")}</dl><div><button class="yes" data-c="/approve ${esc(k)}">Approve</button><button class="no" data-c="/reject ${esc(k)}">Reject</button></div></div>`).join("") || `<div class="none">Nothing waiting</div>`;
  $$("#pending [data-c]").forEach((b) => (b.onclick = () => send(b.dataset.c, b.textContent)));
  $("#log").innerHTML = [...s.log].reverse().map((x) => `<div class="ev ${x.event}"><i></i>${esc(WORDS[x.event] || x.event)} ${esc((x.tool || "").replaceAll("_", " "))}<small>${esc(x.at.slice(11, 19))}</small></div>`).join("") || `<div class="none">Nothing yet</div>`;
}
async function send(text, label) {
  add("me", esc(label || text));
  $("#t").value = "";
  const wait = add("bot", "");
  await busy(wait, "Thinking", async () => {
    const s = await api("send", { text });
    show(s);
    const reply = s.reply.replace(/\nWaiting for you:[^]*$|^Waiting for you:[^]*$/, "").trim();
    return esc(reply || "I have put that on the right for you to approve. Nothing has been sent.");
  });
  $("#thread").scrollTop = 1e9;
}
$("#chips").innerHTML = SAY.map(([n], i) => `<button data-i="${i}">${n}</button>`).join("");
$$("#chips button").forEach((b) => (b.onclick = () => send(SAY[b.dataset.i][1])));
$("#form").onsubmit = (e) => { e.preventDefault(); if ($("#t").value.trim()) send($("#t").value); };
api("state").then(show);
