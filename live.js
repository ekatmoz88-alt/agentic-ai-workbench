/* Public portfolio UI for the FastAPI workflow endpoint. */
(function () {
  "use strict";

  var workflowView = document.getElementById("workflow");
  if (!workflowView) return;

  var style = document.createElement("style");
  style.textContent =
    ".live-panel{background:#fff;border:1px solid #e6eaf0;border-radius:12px;padding:18px;margin:18px 0}" +
    ".live-panel h2{margin:0 0 6px;font-size:17px}" +
    ".live-panel p{color:#718096;font-size:11px;line-height:1.6}" +
    ".live-panel input,.live-panel textarea{box-sizing:border-box;width:100%;border:1px solid #e1e6ee;border-radius:8px;padding:10px;font:12px Arial;color:#243247;background:#fbfcfe}" +
    ".live-panel textarea{min-height:84px;resize:vertical}" +
    ".live-controls{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;margin:8px 0 14px}" +
    ".live-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:10px}" +
    ".live-status{display:inline-flex;padding:5px 9px;border-radius:20px;background:#f1f5fb;color:#65738a;font-size:10px;font-weight:700}" +
    ".live-status.ok{background:#edf8f2;color:#27815f}.live-status.bad{background:#fff1ef;color:#b64e43}" +
    ".live-output{display:grid;gap:9px;margin-top:14px}" +
    ".live-agent{border:1px solid #e6eaf0;border-radius:8px;padding:11px}" +
    ".live-agent b{font-size:11px}.live-agent pre{white-space:pre-wrap;overflow-wrap:anywhere;font:11px/1.65 monospace;color:#596981;margin:8px 0 0}" +
    ".live-warning{background:#fff8e9;border:1px solid #f1dfb8;padding:10px;border-radius:8px;font-size:11px;color:#795d25}" +
    "@media(max-width:640px){.live-controls{grid-template-columns:1fr}}";
  document.head.appendChild(style);

  var panel = document.createElement("section");
  panel.className = "live-panel";
  panel.innerHTML =
    '<h2>Run the live agent workflow</h2>' +
    '<p>This calls the FastAPI backend connected to this portfolio demo. The default cloud mode is deterministic and does not need a paid model or an API key.</p>' +
    '<label for="workbench-api-url">Backend public URL</label>' +
    '<div class="live-controls"><input id="workbench-api-url" type="url" placeholder="https://your-service.onrender.com" autocomplete="url"><button class="secondary" id="workbench-api-check">Check connection</button></div>' +
    '<label for="workbench-task">Describe a task</label>' +
    '<textarea id="workbench-task">When a customer places an order, send the order details to the CRM and notify the warehouse.</textarea>' +
    '<div class="live-actions"><button class="primary" id="workbench-run">▶ Run five agents</button><span class="live-status" id="workbench-status">Backend URL required</span></div>' +
    '<div class="live-output" id="workbench-output" aria-live="polite"></div>' +
    '<div class="live-warning">Do not enter passwords, personal information, confidential business data or real customer records. This is a public portfolio prototype, not a production integration service.</div>';

  var intro = workflowView.querySelector(".intro");
  if (intro) intro.insertAdjacentElement("afterend", panel);
  else workflowView.insertBefore(panel, workflowView.firstChild);

  var urlInput = document.getElementById("workbench-api-url");
  var configuredApiUrl = (window.WORKBENCH_API_URL || "").trim();
  if (configuredApiUrl) {
    urlInput.value = configuredApiUrl;
    var urlLabel = panel.querySelector("label[for=workbench-api-url]");
    var urlControls = urlInput.parentElement;
    if (urlLabel) urlLabel.hidden = true;
    if (urlControls) urlControls.hidden = true;
  }
  var status = document.getElementById("workbench-status");
  var output = document.getElementById("workbench-output");
  var checkButton = document.getElementById("workbench-api-check");
  var runButton = document.getElementById("workbench-run");

  function baseUrl() {
    return (configuredApiUrl || urlInput.value.trim()).replace(/\/+$/, "");
  }

  function setStatus(message, kind) {
    status.textContent = message;
    status.className = "live-status" + (kind ? " " + kind : "");
  }

  function addText(parent, tag, className, value) {
    var element = document.createElement(tag);
    if (className) element.className = className;
    element.textContent = String(value == null ? "" : value);
    parent.appendChild(element);
    return element;
  }

  async function checkConnection() {
    if (!baseUrl()) {
      setStatus("Enter the backend URL", "bad");
      return false;
    }
    setStatus("Connecting…", "");
    output.replaceChildren();
    try {
      var responses = await Promise.all([
        fetch(baseUrl() + "/health"),
        fetch(baseUrl() + "/api/v1/agents")
      ]);
      if (!responses[0].ok || !responses[1].ok) {
        throw new Error("The backend returned an HTTP error.");
      }
      var health = await responses[0].json();
      var agents = await responses[1].json();
      setStatus("Connected · " + agents.length + " agents", "ok");
      addText(output, "p", "", "API status: " + health.status + ". Registered agents: " + agents.map(function (agent) { return agent.name; }).join(", "));
      return true;
    } catch (error) {
      setStatus("Connection failed", "bad");
      addText(output, "p", "", error.message + " Check the service URL, deployment status and browser CORS settings.");
      return false;
    }
  }

  checkButton.addEventListener("click", checkConnection);

  runButton.addEventListener("click", async function () {
    var task = document.getElementById("workbench-task").value.trim();
    if (task.length < 5 || task.length > 4000) {
      setStatus("Task must contain 5–4000 characters", "bad");
      return;
    }
    if (!baseUrl()) {
      setStatus("Enter the backend URL first", "bad");
      return;
    }

    runButton.disabled = true;
    runButton.textContent = "Agents are working…";
    output.replaceChildren();
    setStatus("Workflow running…", "");
    try {
      var response = await fetch(baseUrl() + "/api/v1/workflows/run", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({task: task})
      });
      var result = await response.json();
      if (!response.ok) throw new Error("Workflow request failed with HTTP " + response.status + ".");
      var qa = (result.results || []).find(function (item) { return item.agent_id === "qa"; });
      var verdict = qa && qa.qa_verdict ? qa.qa_verdict.verdict : "Not available";
      var allAgentsReturned = (result.results || []).length === 5 && (result.results || []).every(function (item) { return item.status === "completed"; });
      setStatus((allAgentsReturned ? "Run finished" : "Run interrupted") + " · QA " + verdict, verdict === "PASS" ? "ok" : "bad");
      addText(output, "p", "", "Run ID: " + result.workflow_id + " · " + (result.results || []).length + " agent outputs");
      (result.results || []).forEach(function (agent) {
        var card = document.createElement("article");
        card.className = "live-agent";
        addText(card, "b", "", agent.agent_id.replace(/_/g, " ").toUpperCase() + " · " + agent.status.toUpperCase());
        addText(card, "p", "", agent.summary);
        Object.keys(agent.artifacts || {}).forEach(function (key) {
          addText(card, "small", "", key.replace(/_/g, " ").toUpperCase());
          addText(card, "pre", "", agent.artifacts[key]);
        });
        if (agent.qa_verdict) {
          addText(card, "p", "", "QA verdict: " + agent.qa_verdict.verdict + " · Findings: " + agent.qa_verdict.findings.length);
        }
        output.appendChild(card);
      });
      addText(output, "p", "", result.final_report);
    } catch (error) {
      setStatus("Workflow failed", "bad");
      addText(output, "p", "", error.message + " Check the backend service logs.");
    } finally {
      runButton.disabled = false;
      runButton.textContent = "▶ Run five agents";
    }
  });

  var savedUrl = "";
  try { savedUrl = window.localStorage.getItem("agentic-workbench-api-url") || ""; } catch (error) {}
  if (savedUrl && !configuredApiUrl) urlInput.value = savedUrl;
  urlInput.addEventListener("change", function () {
    try { window.localStorage.setItem("agentic-workbench-api-url", urlInput.value.trim()); } catch (error) {}
    setStatus(urlInput.value.trim() ? "Ready to connect" : "Backend URL required", "");
  });

  if (configuredApiUrl) checkConnection();
})();
