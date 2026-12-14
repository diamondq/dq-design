// dq-design notification plugin for OpenCode (TC-D54), written by `dq-design init --agent-hooks`. Commit it with the
// project. It passes the events that mean "the user is being waited for" and "the user answered" to
// ../hooks/dq_design_hook.py, which starts or cancels the delayed notification. It only listens: it changes nothing in
// the session or its permissions, and every failure is ignored.
import { spawn } from "node:child_process"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const LAUNCHER = join(dirname(fileURLToPath(import.meta.url)), "..", "hooks", "dq_design_hook.py")
const ENDINGS = ["session.execution.succeeded", "session.execution.failed", "session.execution.interrupted"]
const TYPES = [
  "form.created",
  "form.replied",
  "form.cancelled",
  "permission.asked",
  "permission.replied",
  "session.execution.started",
  "session.text.ended",
  ...ENDINGS,
]

function run(python, type, input) {
  return new Promise((resolve) => {
    try {
      const child = spawn(python, [LAUNCHER, "opencode", type], {
        stdio: ["pipe", "ignore", "ignore"],
        windowsHide: true,
      })
      const timer = setTimeout(() => {
        child.kill()
        resolve(true)
      }, 30000)
      timer.unref?.()
      child.on("error", () => {
        clearTimeout(timer)
        resolve(false)
      })
      child.on("close", (code) => {
        clearTimeout(timer)
        resolve(code === 0)
      })
      child.stdin.on("error", () => {})
      child.stdin.end(input)
    } catch {
      resolve(false)
    }
  })
}

async function send(message) {
  const input = JSON.stringify(message)
  for (const python of ["python", "python3"]) {
    if (await run(python, message.type, input)) return
  }
}

export default {
  id: "dq-design-notify",
  setup: async (ctx) => {
    try {
      if (typeof ctx?.event?.subscribe !== "function") return
      const controller = new AbortController()
      const here = ctx.location?.directory
      const texts = new Map() // the last reply of each session, to find the id its question names
      let queue = Promise.resolve() // one hook at a time, so that a cancel never overtakes its start

      const handle = async (event) => {
        const type = event?.type
        const data = event?.data
        if (!TYPES.includes(type) || !data) return
        if (here && event.location?.directory && event.location.directory !== here) return
        const sessionID = data.sessionID ?? data.form?.sessionID
        if (type === "session.text.ended") {
          if (typeof data.text !== "string") return
          texts.delete(sessionID)
          texts.set(sessionID, data.text.slice(-4000))
          if (texts.size > 64) texts.delete(texts.keys().next().value)
          return
        }
        const message = { type, data }
        if (type === "session.execution.started") texts.delete(sessionID)
        if (ENDINGS.includes(type)) {
          // A session with a parent is a subagent's. One that cannot be looked up is treated as one.
          let session
          try {
            const found = await ctx.session.get({ sessionID })
            session = found?.data ?? found
          } catch {}
          if (here && session?.location?.directory && session.location.directory !== here) return
          message.subagent = session?.id !== sessionID || Boolean(session?.parentID)
          message.text = texts.get(sessionID)
        }
        queue = queue.then(() => send(message)).catch(() => {})
      }

      const consume = async () => {
        for await (const event of ctx.event.subscribe({ signal: controller.signal, types: TYPES })) {
          try {
            await handle(event)
          } catch {}
        }
      }
      consume().catch(() => {})
      return () => controller.abort()
    } catch {}
  },
}
