from fastapi.responses import HTMLResponse


PORTAL_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fintrust | Dispute Investigation</title>
  <style>
    :root{font-family:Inter,system-ui,sans-serif;color:#142c3c;background:#f3f7f8}
    body{margin:0}.bar{background:#12384b;color:white;padding:1.2rem max(6vw,1.5rem)}
    main{max-width:980px;margin:2rem auto;padding:0 1.25rem}.workspace{background:white;border:1px solid #dbe5e8;border-radius:8px;padding:1.5rem}
    h1{margin-top:0;font-size:1.5rem}.muted{color:#536b78;line-height:1.5}
    label{display:grid;gap:.3rem;color:#35515f;font-size:.92rem}
    input,select,textarea,button{font:inherit;padding:.65rem;border-radius:5px;border:1px solid #b8cbd2}
    textarea{min-height:5rem;resize:vertical}button{background:#087e83;color:#fff;border:0;cursor:pointer}
    .fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.75rem;align-items:end}
    form,section{margin:1rem 0}section+section{border-top:1px solid #dbe5e8;padding-top:1rem}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f8f9;padding:.85rem;border-radius:5px;max-height:24rem;overflow:auto}
    .auth{max-width:680px}.notice{color:#9a4023;min-height:1.3rem}a{color:#087e83}
    @media(max-width:600px){main{margin:1rem auto}.workspace{padding:1rem}}
  </style>
</head>
<body>
  <header class="bar"><strong>FINTRUST BANK</strong> &nbsp; | &nbsp; Dispute investigation</header>
  <main><div class="workspace">
    <h1>Analyst review workspace</h1>
    <p class="muted">Evidence access is read-only. Consequential dispositions require an authenticated analyst.</p>
    <section class="auth">
      <h2>Analyst access</h2>
      <div class="fields">
        <label>Username<input id="username" autocomplete="username"></label>
        <label>Password<input id="password" type="password" autocomplete="current-password"></label>
        <button id="refresh">Load cases</button>
      </div>
      <p id="notice" class="notice" role="status"></p>
    </section>
    <section>
      <h2>Submit complaint</h2>
      <form id="complaint" class="fields">
        <label>Customer ID<input id="customer" required value="CUST-1024"></label>
        <label>Transaction ID<input id="transaction" required value="TXN-98765"></label>
        <label>Customer statement<textarea id="claim" required maxlength="4000"></textarea></label>
        <button type="submit">Create case</button>
      </form>
    </section>
    <section>
      <h2>Case workflow</h2>
      <form id="statusForm" class="fields">
        <label>Case<select id="case"></select></label>
        <label>Runtime<select id="runtime"><option value="langgraph">LangGraph</option><option value="adk">Google ADK</option></select></label>
        <button id="statusButton" type="button">View status</button>
        <button type="submit">Investigate</button>
      </form>
      <form id="review" class="fields">
        <label>Analyst decision<select id="decision"><option value="approve">Approve for routing</option><option value="reject">Reject</option><option value="request_more_information">Request more information</option></select></label>
        <label>Rationale<textarea id="rationale" required maxlength="2000"></textarea></label>
        <button type="submit">Record review</button>
      </form>
      <pre id="result" aria-live="polite">Authenticate to load the case queue.</pre>
    </section>
    <p><a href="/and/docs">API documentation</a></p>
  </div></main>
  <script>
    const output = document.querySelector("#result");
    const notice = document.querySelector("#notice");
    const selectedCase = document.querySelector("#case");
    const authHeader = () => "Basic " + btoa(`${document.querySelector("#username").value}:${document.querySelector("#password").value}`);
    async function request(path, options = {}) {
      const response = await fetch(path, {
        ...options,
        headers: {"Authorization": authHeader(), "Content-Type": "application/json", ...(options.headers || {})}
      });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`);
      return body;
    }
    async function loadCases() {
      try {
        const cases = await request("/cases");
        selectedCase.replaceChildren(...cases.map(item => {
          const option = document.createElement("option");
          option.value = item.case_id;
          option.textContent = `${item.case_id} · ${item.status}`;
          return option;
        }));
        notice.textContent = `${cases.length} cases loaded.`;
      } catch (error) { notice.textContent = error.message; }
    }
    document.querySelector("#refresh").addEventListener("click", loadCases);
    document.querySelector("#complaint").addEventListener("submit", async event => {
      event.preventDefault();
      try {
        const record = await request("/cases", {method:"POST", body:JSON.stringify({
          customer_id:document.querySelector("#customer").value,
          transaction_id:document.querySelector("#transaction").value,
          claim:document.querySelector("#claim").value
        })});
        await loadCases();
        selectedCase.value = record.case_id;
        output.textContent = JSON.stringify(record, null, 2);
      } catch (error) { output.textContent = error.message; }
    });
    document.querySelector("#statusButton").addEventListener("click", async () => {
      try { output.textContent = JSON.stringify(await request(`/cases/${encodeURIComponent(selectedCase.value)}`), null, 2); }
      catch (error) { output.textContent = error.message; }
    });
    document.querySelector("#statusForm").addEventListener("submit", async event => {
      event.preventDefault();
      try {
        const runtime = document.querySelector("#runtime").value;
        const report = await request(`/investigate?runtime=${encodeURIComponent(runtime)}`, {
          method:"POST", body:JSON.stringify({case_id:selectedCase.value})
        });
        output.textContent = JSON.stringify(report, null, 2);
        await loadCases();
      } catch (error) { output.textContent = error.message; }
    });
    document.querySelector("#review").addEventListener("submit", async event => {
      event.preventDefault();
      try {
        const reviewed = await request("/review", {method:"POST", body:JSON.stringify({
          case_id:selectedCase.value,
          decision:document.querySelector("#decision").value,
          note:document.querySelector("#rationale").value
        })});
        output.textContent = JSON.stringify(reviewed, null, 2);
        await loadCases();
      } catch (error) { output.textContent = error.message; }
    });
  </script>
</body>
</html>"""


def portal_response() -> HTMLResponse:
    return HTMLResponse(PORTAL_HTML)