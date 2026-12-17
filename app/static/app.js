const message = document.querySelector("#message");
const send = document.querySelector("#send");

document.querySelectorAll(".example").forEach((button) => {
  button.addEventListener("click", () => { message.value = button.dataset.prompt; });
});

send.addEventListener("click", async () => {
  const status = document.querySelector("#status");
  const answer = document.querySelector("#answer");
  const tools = document.querySelector("#tools");
  if (!message.value.trim()) { status.textContent = "Enter a message first."; return; }
  send.disabled = true;
  status.textContent = "Thinking and checking whether a tool is needed...";
  answer.textContent = "";
  try {
    const response = await fetch("/api/chat", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message.value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed.");
    answer.textContent = data.answer;
    tools.textContent = "Tools used: " + (data.tool_calls.length ? data.tool_calls.join(", ") : "none");
    status.textContent = "Completed using " + data.model + ".";
  } catch (error) { status.textContent = error.message; }
  finally { send.disabled = false; }
});
