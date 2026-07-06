/**
 * SpecSage embeddable chat widget.
 * Drop the <script> snippet from embed-snippet.html onto any page; this file
 * renders a floating launcher + chat panel and talks to the /chat endpoint.
 */
(function () {
  const API_BASE = window.SPECSAGE_API_BASE || "http://localhost:8000";

  const style = document.createElement("style");
  style.textContent = `
    #specsage-launcher { position: fixed; bottom: 24px; right: 24px; width: 56px; height: 56px;
      border-radius: 50%; background: #34d399; color: #0f172a; border: none; cursor: pointer;
      font-size: 22px; box-shadow: 0 4px 14px rgba(0,0,0,.25); z-index: 9999; }
    #specsage-panel { position: fixed; bottom: 92px; right: 24px; width: 340px; max-height: 480px;
      background: #0f172a; color: #e2e8f0; border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,.35);
      display: none; flex-direction: column; overflow: hidden; z-index: 9999; font-family: sans-serif; }
    #specsage-panel.open { display: flex; }
    #specsage-header { padding: 12px 16px; background: #111827; font-weight: 600; }
    #specsage-messages { flex: 1; overflow-y: auto; padding: 12px; font-size: 14px; }
    #specsage-messages .msg { margin-bottom: 10px; line-height: 1.4; }
    #specsage-messages .user { color: #93c5fd; }
    #specsage-messages .bot { color: #e2e8f0; }
    #specsage-inputrow { display: flex; border-top: 1px solid #1f2937; }
    #specsage-input { flex: 1; padding: 10px; background: transparent; border: none; color: #e2e8f0; }
    #specsage-send { border: none; background: #34d399; color: #0f172a; padding: 0 14px; cursor: pointer; }
  `;
  document.head.appendChild(style);

  const launcher = document.createElement("button");
  launcher.id = "specsage-launcher";
  launcher.textContent = "?";
  document.body.appendChild(launcher);

  const panel = document.createElement("div");
  panel.id = "specsage-panel";
  panel.innerHTML = `
    <div id="specsage-header">Ask about our products</div>
    <div id="specsage-messages"></div>
    <div id="specsage-inputrow">
      <input id="specsage-input" type="text" placeholder="e.g. What's the flow rate of the AeroFlow X1?" />
      <button id="specsage-send">Send</button>
    </div>
  `;
  document.body.appendChild(panel);

  const messages = panel.querySelector("#specsage-messages");
  const input = panel.querySelector("#specsage-input");

  function appendMessage(text, role) {
    const el = document.createElement("div");
    el.className = `msg ${role}`;
    el.textContent = text;
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
  }

  async function ask(question) {
    appendMessage(question, "user");
    input.value = "";
    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await response.json();
      appendMessage(data.answer, "bot");
    } catch (err) {
      appendMessage("Sorry, something went wrong reaching the product assistant.", "bot");
    }
  }

  launcher.addEventListener("click", () => panel.classList.toggle("open"));
  panel.querySelector("#specsage-send").addEventListener("click", () => {
    if (input.value.trim()) ask(input.value.trim());
  });
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && input.value.trim()) ask(input.value.trim());
  });
})();
