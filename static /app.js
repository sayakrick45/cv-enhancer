const $ = s => document.querySelector(s);
const file = $("#cv"), btn = $("#analyseBtn"), msg = $("#msg"), out = $("#results");

$(".drop").addEventListener("click", () => file.click());
file.addEventListener("change", () => {
  const f = file.files[0];
  msg.textContent = "";
  if (!f) { $("#fname").textContent = "No file chosen"; btn.disabled = true; return; }
  const ok = f.name.toLowerCase().endsWith(".pdf") && f.size <= 5 * 1024 * 1024;
  if (!ok) { msg.textContent = "Choose a PDF file under 5 MB."; file.value = ""; $("#fname").textContent = "No file chosen"; }
  else $("#fname").textContent = f.name;
  btn.disabled = !ok;
});

$("#form").addEventListener("submit", async e => {
  e.preventDefault();
  btn.disabled = true; btn.textContent = "Analysing…"; msg.textContent = "";
  try {
    const res = await fetch("/analyze", { method: "POST", body: new FormData(e.target) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong. Try again.");
    render(data);
  } catch (err) { msg.textContent = err.message; }
  btn.disabled = false; btn.textContent = "Analyse CV";
});

const chips = (list, cls, empty) =>
  list.length ? list.map(s => `<span class="chip ${cls}">${s}</span>`).join("") : `<span class="muted">${empty}</span>`;

function render(d) {
  const verdict = d.percent >= 75 ? "Strong match" : d.percent >= 50 ? "Good start" : "Needs work";
  out.hidden = false;
  out.innerHTML = `
    <h2>Your results</h2>
    <div class="dash">
      <div class="ring" style="--p:${d.percent}"><div><span>${d.percent}%<small>match</small></span></div></div>
      <div>
        <h3>${verdict} for ${d.source}</h3>
        <p>You show ${d.matched.length} of ${d.required.length} required skills.</p>
        <div class="stats">
          <div><b>${d.matched.length}</b>matched</div><div><b>${d.missing.length}</b>missing</div>
          <div><b>${d.improve.length}</b>to strengthen</div><div><b>${d.words}</b>words in CV</div>
        </div>
      </div>
    </div>
    <div class="lists">
      <div><h3>Matched skills</h3>${chips(d.matched, "ok", "No matches yet.")}</div>
      <div><h3>Missing skills</h3>${chips(d.missing, "no", "Nothing missing.")}</div>
      <div><h3>Needs improvement</h3><p class="muted">Required skills mentioned only once. Add projects or results that show them.</p>${chips(d.improve, "mid", "All matched skills are well covered.")}</div>
      <div><h3>Other skills on your CV</h3>${chips(d.extra, "ex", "None found.")}</div>
    </div>`;
  out.scrollIntoView({ behavior: "smooth" });
}
