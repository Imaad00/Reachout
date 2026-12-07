const $ = (s) => document.querySelector(s),
  E = (s) =>
    String(s ?? "").replace(
      /[&<>"]/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c],
    );
const api = async (u, o) => {
  const r = await fetch(u, o);
  const j = await r.json().catch(() => null);
  if (!r.ok) throw new Error(j?.error || r.status);
  return j;
};
const J = (b) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(b),
});
const STEPS = [
    "Your background",
    "People",
    "Email studio",
    "Email lab",
    "Tracker",
  ],
  STATUSES = ["Drafted", "Test sent", "Replied", "Interview", "Closed"];
const TONES = {
  builder: "Builder",
  alumni: "Alumni",
  hook: "Product hook",
  short: "Short",
};
const st = {
  step: 0,
  profile: {
    name: "",
    education: [],
    companies: [],
    skills: [],
    interests: [],
    goal: "",
    self_email: "",
  },
  matches: [],
  f: { sector: "", stage: "", city: "", q: "" },
  meta: { sectors: [], stages: [], cities: [] },
  cur: null,
  person: null,
  draft: null,
  tone: "builder",
  to: "",
};
const toast = (m) => {
  const t = $("#toast");
  t.textContent = m;
  t.classList.add("on");
  clearTimeout(toast.t);
  toast.t = setTimeout(() => t.classList.remove("on"), 2600);
};
const csv = (a) => (a || []).join(", "),
  unc = (s) =>
    s
      .split(",")
      .map((x) => x.trim())
      .filter(Boolean);
function go(i) {
  st.step = i;
  $("#drawer").classList.remove("open");
  render();
}
const IC = [
  '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
  '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M16 5.5a3 3 0 0 1 0 5.6M18 14.5c1.8.7 3 2.5 3 5.5"/>',
  '<path d="M4 6h16v12H4z"/><path d="m4 7 8 6 8-6"/>',
  '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4A2 2 0 0 0 19 18l-5-9V3"/>',
  '<path d="M4 4h6v16H4zM14 4h6v10h-6z"/>',
];
const nOut = { n: 0 };
function nav() {
  $("#steps").innerHTML = STEPS.map(
    (s, i) =>
      `<button class="${i == st.step ? "on" : ""}" onclick="go(${i})" ${i == st.step ? 'aria-current="page"' : ""}><svg viewBox="0 0 24 24" aria-hidden="true">${IC[i]}</svg>${s}${i == 1 && st.matches.length ? `<em>${st.matches.length}</em>` : ""}${i == 4 && nOut.n ? `<em>${nOut.n}</em>` : ""}</button>`,
  ).join("");
}
function render() {
  nav();
  [vProfile, vPeople, vStudio, vLab, vTrack][st.step]();
  window.scrollTo(0, 0);
  api("/api/outreach")
    .then((r) => {
      if (r.length !== nOut.n) {
        nOut.n = r.length;
        nav();
      }
    })
    .catch(() => {});
}
function toggleTheme() {
  const d = document.documentElement.classList.toggle("dark");
  try {
    localStorage.theme = d ? "dark" : "light";
  } catch {}
}
const sig = (n) =>
  `<div class="sig" aria-hidden="true">${[1, 2, 3, 4, 5].map((k) => `<i class="${n >= k * 20 - 10 ? "f" : ""}"></i>`).join("")}</div>`;
/* 1. background */
function vProfile() {
  const p = st.profile;
  $("#main").innerHTML = `<h2>Tell us who you are</h2>
<p class="sub">Paste your CV or upload a PDF or text file. We pull out the facts we will use in your emails, and you can correct every one.</p>
<div class="card"><label for="cv">CV text</label><textarea id="cv" placeholder="Paste your CV here"></textarea>
<div class="bar"><input type="file" id="file" accept=".pdf,.txt,.md" style="width:auto"><button class="btn alt" onclick="extract()">Extract facts</button></div></div>
<div class="card"><div class="two"><div><label for="f_name">Name</label><input id="f_name" value="${E(p.name)}"></div><div><label for="f_self">Your email (for test sends)</label><input id="f_self" value="${E(p.self_email)}"></div></div>
<label for="f_edu">Education (comma separated)</label><input id="f_edu" value="${E(csv(p.education))}">
<label for="f_co">Past companies and labs</label><input id="f_co" value="${E(csv(p.companies))}">
<label for="f_sk">Skills</label><input id="f_sk" value="${E(csv(p.skills))}">
<label for="f_in">Interests (fintech, ai, edtech, hiring, healthtech, commerce, devtools, mobility, audio)</label><input id="f_in" value="${E(csv(p.interests))}">
<div class="two"><div><label for="f_ci">Preferred cities (optional)</label><input id="f_ci" value="${E(csv(p.cities))}"></div><div><label for="f_stg">Preferred stages (optional)</label><input id="f_stg" placeholder="early, growth" value="${E(csv(p.stages))}"></div></div>
<label for="f_goal">What are you looking for?</label><input id="f_goal" placeholder="a founding-engineer role where I own a product end to end" value="${E(p.goal)}">
<div class="bar"><button class="btn" onclick="saveProfile()">Find people</button></div></div>`;
}
async function extract() {
  const fd = new FormData();
  fd.append("text", $("#cv").value);
  const f = $("#file").files[0];
  if (f) fd.append("file", f);
  try {
    const x = await api("/api/profile/extract", { method: "POST", body: fd });
    st.profile = {
      ...st.profile,
      ...x,
      goal: $("#f_goal").value,
      self_email: x.self_email || $("#f_self").value,
    };
    vProfile();
    toast("Facts extracted. Check them below.");
  } catch {
    toast("Could not read that file. Paste the text instead.");
  }
}
async function saveProfile() {
  st.profile = {
    name: $("#f_name").value.trim(),
    self_email: $("#f_self").value.trim(),
    education: unc($("#f_edu").value),
    companies: unc($("#f_co").value),
    skills: unc($("#f_sk").value.toLowerCase()),
    interests: unc($("#f_in").value.toLowerCase()),
    cities: unc($("#f_ci").value),
    stages: unc($("#f_stg").value.toLowerCase()),
    goal: $("#f_goal").value.trim(),
  };
  if (
    !st.profile.name ||
    (!st.profile.skills.length && !st.profile.interests.length)
  )
    return toast("Add your name and at least one skill or interest.");
  await api("/api/profile", J(st.profile));
  await loadMatches();
  go(1);
}
/* 2. people */
async function loadMatches() {
  st.matches = await api("/api/match", J(st.f));
}
const sel = (id, k, opts, label) =>
  `<select id="${id}" aria-label="${label}" onchange="st.f.${k}=this.value;refresh()" style="width:auto"><option value="">${label}</option>${opts.map((o) => `<option ${st.f[k] == o ? "selected" : ""}>${E(o)}</option>`).join("")}</select>`;
async function vPeople() {
  if (!st.meta.sectors.length) st.meta = await api("/api/startups");
  $("#main").innerHTML =
    `<h2>Founders worth writing to</h2><p class="sub">${st.meta.count} startups, ${st.meta.founders} founders. Ranked on four visible parts: education, skills, interests and fit. Open a row for the full breakdown.</p>
  <div class="bar" style="margin:0 0 16px">${sel("s1", "sector", st.meta.sectors, "All sectors")}${sel("s2", "stage", st.meta.stages, "All stages")}${sel("s3", "city", st.meta.cities, "All cities")}<span class="hint"><kbd>/</kbd> to search</span><input id="q" placeholder="Search founder or company" value="${E(st.f.q)}" style="width:240px" oninput="st.f.q=this.value;refresh()"></div><div id="list"></div>`;
  list();
}
async function refresh() {
  await loadMatches();
  list();
}
function list() {
  const m = st.matches;
  $("#list").innerHTML = m.length
    ? m
        .map(
          (
            x,
            i,
          ) => `<div class="row" tabindex="0" role="button" onclick="openP(${i})" onkeydown="if(event.key=='Enter')openP(${i})"><div class="rk">${i + 1}</div>
<div><div class="nm">${E(x.founder)} <span class="co">${E(x.role)}, ${E(x.company)} (${E(x.city)}, ${E(x.stage)})</span></div><div>${
            x.reasons
              .slice(0, 3)
              .map(
                (r) =>
                  `<span class="chip ${/studied/.test(r) ? "thread" : ""}">${E(r)}</span>`,
              )
              .join("") || '<span class="hint">No shared facts yet</span>'
          }</div></div>
<div><div class="sc">${x.score}</div>${sig(x.score)}</div></div>`,
        )
        .join("")
    : `<div class="empty">No one matches these filters. Clear a filter or add skills on the first step.</div>`;
}
document.addEventListener("keydown", (e) => {
  if (
    e.key == "/" &&
    st.step == 1 &&
    !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)
  ) {
    e.preventDefault();
    $("#q")?.focus();
  }
  if (e.key == "Escape") $("#drawer").classList.remove("open");
});
async function openP(i) {
  const x = (st.cur = st.matches[i]);
  const p = (st.person = await api(`/api/person/${x.sid}/${x.fidx}`));
  const D = [
    ["Education", 20, "education"],
    ["Skills and stack", 40, "skills"],
    ["Interests", 25, "interests"],
    ["Fit", 15, "fit"],
  ];
  $("#drawer").innerHTML =
    `<button class="btn alt" onclick="$('#drawer').classList.remove('open')">Close</button><h2 style="margin-top:18px">${E(p.founder.name)}</h2>
  <p class="sub">${E(p.founder.role)}, ${E(p.startup.name)}${p.founder.school ? `<br>Studied at ${E(p.founder.school)}` : ""}</p>
  <div class="card"><b>Why ${x.score} out of 100</b>${D.map(([n, mx, k]) => `<div class="dim"><span>${n}</span><div class="meter"><i style="width:${(100 * x.dims[k]) / mx}%"></i></div><span>${x.dims[k]}/${mx}</span></div>`).join("")}</div>
  <div class="card"><b>${E(p.startup.name)}</b><div class="co">${E(p.startup.city)}, ${E(p.startup.sector)}, ${E(p.startup.stage)} stage</div><p>It is ${E(p.startup.blurb)}.</p>${p.startup.tags.map((t) => `<span class="chip">${E(t)}</span>`).join("")}${p.colleagues.length ? `<p class="hint">Also there: ${E(p.colleagues.join(", "))}</p>` : ""}</div>
  <b>Email guesses at ${E(p.startup.domain)}</b><p class="hint">Pattern guesses with how common each is. None are verified.</p>
  ${p.candidates.map((c) => `<div class="cand"><span>${E(c.email)}</span><span class="hint">${Math.round(c.prior * 100)}% · ${E(c.note)}</span></div>`).join("")}
  <div class="bar"><button class="btn alt" onclick="dnsCheck('${E(p.startup.domain)}','dnsout')">Check domain</button><button class="btn" onclick="mkDraft()">Draft email</button></div><div id="dnsout" class="hint" style="margin-top:12px"></div>`;
  $("#drawer").classList.add("open");
}
const dnsHtml = (r) =>
  r.error && !r.mx_ok
    ? `No mail records found (${E(r.error)}). Check the spelling or your network.`
    : `<b>${r.mx_ok ? "Accepts mail" : "No MX records"}</b> via ${E(r.provider)} in ${r.ms} ms<br>SPF ${r.spf ? "found" : "missing"} · DMARC ${r.dmarc ? "found" : "missing"}${r.catch_all_risk ? "<br>This provider often accepts any address, so a pattern check cannot prove a mailbox exists." : ""}<br><span class="co">${E((r.mx || []).join(", "))}</span>`;
const toDomain = (s) =>
  (s || "")
    .trim()
    .toLowerCase()
    .replace(/^[a-z]+:\/\//, "")
    .split("@")
    .pop()
    .split(/[\/?#:\s]/)[0]
    .replace(/^www\./, "");
async function dnsCheck(d, out) {
  const o = $("#" + out),
    dom = toDomain(d);
  if (!dom.includes(".")) {
    o.textContent = "Enter a domain or email address, like example.com.";
    return;
  }
  o.textContent = "Checking " + dom + "...";
  try {
    o.innerHTML =
      `<div class="hint">${E(dom)}</div>` +
      dnsHtml(await api("/api/verify/" + encodeURIComponent(dom)));
  } catch (e) {
    o.textContent = e.message;
  }
}
async function mkDraft() {
  st.to = st.person.candidates[0].email;
  await loadDraft();
  go(2);
}
async function loadDraft() {
  st.draft = await api(
    "/api/draft",
    J({ sid: st.cur.sid, fidx: st.cur.fidx, tone: st.tone }),
  );
}
/* 3. studio */
function vStudio() {
  const d = st.draft,
    x = st.cur;
  if (!d) {
    $("#main").innerHTML =
      `<h2>Email studio</h2><div class="empty">Pick someone on the People step and choose Draft email.</div>`;
    return;
  }
  $("#main").innerHTML =
    `<h2>Email to ${E(x.founder)}</h2><p class="sub">Every claim comes from your profile or our database, and the right column shows which.</p>
  <div class="seg" role="group" aria-label="Tone">${Object.entries(TONES)
    .map(
      ([k, v]) =>
        `<button class="${k == st.tone ? "on" : ""}" onclick="setTone('${k}')">${v}</button>`,
    )
    .join("")}</div>
  <div class="studio"><div class="card" style="margin:0"><label for="to">To (guess, unverified)</label><select id="to">${st.person.candidates.map((c) => `<option ${c.email == st.to ? "selected" : ""}>${E(c.email)}</option>`).join("")}</select>
  <label for="sub">Subject</label><input id="sub" value="${E(d.subject)}"><label for="body">Message</label><textarea id="body" style="min-height:290px" oninput="relint()">${E(d.body)}</textarea>
  <div class="bar"><button class="btn" onclick="saveD('Drafted')">Save draft</button><button class="btn alt" onclick="testSend()">Send test to myself</button></div>
  <p class="hint">Founders are never emailed. A test goes only to the address in your profile, and addresses at any startup in the database are blocked.</p></div>
  <div><div class="card"><b>Quality checks</b><div id="chk"></div></div><div class="card"><b>Where each claim comes from</b>${d.facts.map((f) => `<div class="fact"><span>${E(f.claim)}</span><span class="chip thread">${E(f.source)}</span></div>`).join("")}</div></div></div>`;
  showChecks(d.checks);
}
const showChecks = (c) =>
  ($("#chk").innerHTML = c
    .map(
      (k) =>
        `<div class="chk ${k.ok ? "" : "bad"}"><b>${k.ok ? "✓" : "✕"}</b><span>${E(k.label)}</span></div>`,
    )
    .join(""));
async function relint() {
  showChecks(
    await api("/api/lint", J({ body: $("#body").value, tone: st.tone })),
  );
}
async function setTone(t) {
  st.tone = t;
  await loadDraft();
  vStudio();
}
const rec = (s) => ({
  sid: st.cur.sid,
  fidx: st.cur.fidx,
  founder: st.cur.founder,
  email: $("#to").value,
  subject: $("#sub").value,
  body: $("#body").value,
  status: s,
});
async function saveD(s) {
  await api("/api/outreach", J(rec(s)));
  toast("Draft saved to the tracker");
}
async function testSend() {
  try {
    await saveD("Drafted");
    const r = await api(
      "/api/send-test",
      J({
        subject: $("#sub").value,
        body: $("#body").value,
        to: $("#to").value,
        self_email: st.profile.self_email,
        test_mode: true,
      }),
    );
    await api(
      "/api/outreach",
      J({
        sid: st.cur.sid,
        fidx: st.cur.fidx,
        status: r.sent_to_self ? "Test sent" : "Drafted",
      }),
    );
    toast(
      r.sent_to_self
        ? "Test email sent to you"
        : "Saved to the outbox folder (SMTP not set up)",
    );
  } catch (e) {
    toast(e.message);
  }
}
/* 4. lab */
async function vLab() {
  const b = await api("/api/lab");
  const pc = (n, t) => Math.round((100 * n) / t) + "%";
  $("#main").innerHTML =
    `<h2>Email lab</h2><p class="sub">Read-only DNS checks tell you whether a company can receive mail. They cannot prove a person's mailbox exists, so we treat every address as a ranked guess.</p>
  <div class="card"><label for="dom">Check any domain</label><div class="bar" style="margin-top:0"><input id="dom" placeholder="sarvam.ai or founder@sarvam.ai" style="max-width:280px" onkeydown="if(event.key=='Enter')dnsCheck(this.value,'lab1')"><button class="btn" onclick="dnsCheck($('#dom').value,'lab1')">Check</button></div><div id="lab1" style="margin-top:12px"></div></div>
  <div class="card"><b>Benchmark across the database</b>${
    b
      ? `<div style="margin:12px 0"><span class="stat"><b>${b.valid_mx}/${b.domains}</b>accept mail</span><span class="stat"><b>${pc(b.spf, b.domains)}</b>have SPF</span><span class="stat"><b>${pc(b.dmarc, b.domains)}</b>have DMARC</span><span class="stat"><b>${b.median_ms} ms</b>median lookup</span></div>
  <div>${Object.entries(b.providers)
    .map(([k, v]) => `<span class="chip">${E(k)}: ${v}</span>`)
    .join("")}</div>`
      : `<p class="hint">Not run yet. Run <code>python -m engine.verifier</code> on a machine with internet and reload.</p>`
  }</div>
  <div class="card"><b>Cost to verify 1,000 founders (estimates)</b>${[
    [
      "Pattern guess + DNS check",
      "Free",
      "Removes dead domains and ranks patterns",
    ],
    [
      "Bulk mailbox verifier",
      "About $0.5 to $4",
      "Checks the top 1 or 2 patterns per founder",
    ],
    [
      "Catch-all specialist",
      "About $1 to $2",
      "Only for domains that accept everything",
    ],
  ]
    .map(
      (r) =>
        `<div class="fact"><span><b>${r[0]}</b><br><span class="co">${r[2]}</span></span><span>${r[1]}</span></div>`,
    )
    .join("")}</div>`;
}
/* 5. tracker */
async function vTrack() {
  const r = await api("/api/outreach");
  $("#main").innerHTML =
    `<h2>Outreach tracker</h2><p class="sub">Move people along as replies come in. <a href="/api/export.csv">Export CSV</a> · <a href="/api/export.json">Export JSON</a></p>` +
    (r.length
      ? `<div class="kan">${STATUSES.map(
          (s) =>
            `<div class="col"><h3>${s} (${r.filter((x) => x.status == s).length})</h3>${r
              .filter((x) => x.status == s)
              .map(
                (
                  x,
                ) => `<div class="kc"><b>${E(x.founder)}</b><div class="co">${E(x.company)}</div>
 <select aria-label="Status for ${E(x.founder)}" onchange="upd('${x.sid}',${x.fidx},{status:this.value})">${STATUSES.map((o) => `<option ${o == x.status ? "selected" : ""}>${o}</option>`).join("")}</select>
 <input aria-label="Notes" placeholder="Notes" value="${E(x.notes)}" onchange="upd('${x.sid}',${x.fidx},{notes:this.value},1)">
 <div>${x.follow_up ? `<span class="chip">Follow up ${new Date(x.follow_up * 1000).toLocaleDateString()}</span>` : `<button class="btn alt" onclick="upd('${x.sid}',${x.fidx},{follow_days:7})">Remind in 7 days</button>`}</div>
 <div class="hint" style="margin-top:6px">${x.events
   .slice(-2)
   .map((e) => E(e[1]))
   .join(" · ")}</div></div>`,
              )
              .join("")}</div>`,
        ).join("")}</div>`
      : `<div class="empty">Nothing tracked yet. Save a draft in the Email studio and it appears here.</div>`);
}
async function upd(sid, fidx, d, quiet) {
  await api("/api/outreach", J({ sid, fidx, ...d }));
  if (!quiet) vTrack();
}
(async () => {
  try {
    const p = await api("/api/profile");
    if (p) {
      st.profile = p;
      await loadMatches();
    }
  } catch {}
  render();
})();
