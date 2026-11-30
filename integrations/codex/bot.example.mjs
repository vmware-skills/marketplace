// Documentation only. Not executed or a deployable chat service.
// Requires separately approved SDK installation, authentication and model budget.
import { Codex } from "@openai/codex-sdk";

// The caller must authenticate the requester, bind one approved target/window,
// review the Codex host configuration and approve outgoing data before calling.
// This function does not implement those controls or isolate other host tools.
export async function approvedMonitorSummary(approvedTask) {
  if (typeof approvedTask !== "string" || !approvedTask.trim()) {
    throw new TypeError("An approved task is required");
  }
  const codex = new Codex();
  const thread = codex.startThread();
  const result = await thread.run(approvedTask);
  return result.finalResponse;
}
// No top-level invocation, webhook, listener, secret, or automatic delivery.
