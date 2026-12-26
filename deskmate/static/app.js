const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const TRY = ["You charged me twice this month!!", "I spilled water on my router", "Can I pause it for a month? My number is 98765 43210", "Someone else is using my account", "Do you sell mobile phones?"];

function bubble(text, me) {
  $("#log").insertAdjacentHTML("beforeend", `<div class="b ${me ? "me" : ""}">${esc(text)}</div>`);
  $("#log").scrollTop = $("#log").scrollHeight;
}

function show(r) {
  const flags = `${r.upset ? '<span class="flag pink">Customer sounds upset</span>' : ""}${r.masked.length ? `<span class="flag">Hidden: ${esc(r.masked.join(", "))}</span>` : ""}`;
  const related = r.related.length ? `<p class="soft">Closest articles: ${r.related.map((x) => esc(x.title)).join("; ")}</p>` : "";
  if (r.handover) {
    $("#help").innerHTML = `${flags}<div class="stop"><h3>A person should take this one</h3><p>${esc(r.handover)}. Deskmate won't suggest a reply here.</p></div>${related}`;
    return;
  }
  const s = r.suggestion;
  $("#help").innerHTML = `${flags}<label for="reply">Draft reply (edit it before sending)</label><textarea id="reply">${esc(s.reply)}</textarea>
    <blockquote><b>${esc(s.title)}:</b> ${esc(s.quote)}</blockquote>
    <b>Do this too</b><ul>${s.steps.map((x) => `<li>${esc(x)}</li>`).join("")}</ul><button id="send" type="button">Send reply</button>${related}`;
  $("#send").onclick = () => { bubble($("#reply").value, true); $("#help").innerHTML = `<p class="soft">Reply sent. Waiting for the customer's next message.</p>`; };
}

async function ask(message) {
  try {
    const res = await fetch("/api/assist", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ message }) });
    if (!res.ok) throw 0;
    const r = await res.json();
    bubble(r.message);
    show(r);
  } catch { $("#help").innerHTML = `<div class="stop"><h3>Couldn't get a suggestion</h3><p>Check your connection and send the message again.</p></div>`; }
}

$("#ask").onsubmit = (e) => { e.preventDefault(); ask($("#msg").value); $("#msg").value = ""; };
$("#try").innerHTML = TRY.map((t) => `<button type="button">${esc(t)}</button>`).join("");
$("#try").onclick = (e) => { if (e.target.tagName === "BUTTON") ask(e.target.textContent); };
ask(TRY[0]);

fetch("/api/quality").then((r) => r.json()).then((all) => {
  const label = { words: "Words only", characters: "Letter patterns only", both: "Both together (used here)" }, b = all[2];
  $("#qtext").innerHTML = `<p>Tested on ${b.answerable} questions the articles answer and ${b.unanswerable} they don't. Of the ${b.suggested} replies it suggested, <b>${b.suggested_right} were right</b>. It handed over <b>${b.handed_over_correctly} of ${b.unanswerable}</b> questions it had no answer for.</p>
    <div class="wrap"><table><thead><tr><th>Search method</th><th>Right article first</th><th>Suggested replies that were right</th><th>Unanswerable, handed over</th></tr></thead><tbody>
    ${all.map((x) => `<tr class="${x.mode === "both" ? "best" : ""}"><td>${label[x.mode]}</td><td>${x.right_first} of ${x.answerable}</td><td>${x.suggested_right} of ${x.suggested}</td><td>${x.handed_over_correctly} of ${x.unanswerable}</td></tr>`).join("")}</tbody></table></div>
    <p>Its mistakes: ${b.misses.map((m) => `“${esc(m.message)}”`).join(" and ")}.</p>
    <p class="soft">The author wrote the articles, the questions and the list of everyday words, so expect lower scores with real customers.</p>`;
});
fetch("/api/articles").then((r) => r.json()).then((a) => { $("#arts").innerHTML = a.map((x) => `<details><summary>${esc(x.title)}</summary><p>${esc(x.text)}</p></details>`).join(""); });
