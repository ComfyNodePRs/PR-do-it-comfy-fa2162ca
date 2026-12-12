import { StrictMode, useEffect, useMemo, useState, type ComponentType } from 'react'
import { createRoot } from 'react-dom/client'
import { FindScene } from '../duet/scenes'
import { ClaudeScene, EveryScene, GrokScene, MuseScene, ServeScene } from './scenes'
import '../duet/page.css'
import './page.css'

const REPO = 'https://github.com/saitec/comfyui-harness'

type Scene = { id: string; head: string; line: string; Stage: ComponentType }

const SCENES: Scene[] = [
  { id: 'every', head: 'Plug your ComfyUI into any agent.', line: 'Claude, Duet, Grok Bot and Muse all speak MCP. Add the harness once in each, and they share the same six tools.', Stage: EveryScene },
  { id: 'serve', head: 'First, a safe public address.', line: 'Cloud agents call from the internet. A tunnel gives you HTTPS, Caddy lets only the harness through, and the token keeps everyone else out.', Stage: ServeScene },
  { id: 'claude', head: 'In Claude, it’s a custom connector.', line: 'Customize › Connectors › Add custom connector. Paste the address, and put the token in a request header under Advanced settings.', Stage: ClaudeScene },
  { id: 'duet', head: 'Then Duet asks it from the thread.', line: 'Your connectors come along, so Duet can find a recipe your GPU fits before it makes anything.', Stage: FindScene },
  { id: 'grok', head: 'Grok Bot: ask, then approve.', line: 'Ask it to add the server, then check the approval card before you save. The key goes in an X-API-Key header.', Stage: GrokScene },
  { id: 'muse', head: 'Muse: add it under Connectors.', line: 'Settings › Connectors › Add custom connector. Muse asks for the key in its own prompt; never paste it in the chat.', Stage: MuseScene },
]

/* The configurator ----------------------------------------------------- */

type AgentId = 'claude' | 'grok' | 'muse' | 'code' | 'cursor' | 'codex'
const AGENTS: { id: AgentId; name: string; cloud: boolean }[] = [
  { id: 'claude', name: 'Claude & Duet', cloud: true },
  { id: 'grok', name: 'Grok Bot', cloud: true },
  { id: 'muse', name: 'Muse', cloud: true },
  { id: 'code', name: 'Claude Code', cloud: false },
  { id: 'cursor', name: 'Cursor', cloud: false },
  { id: 'codex', name: 'Codex', cloud: false },
]

type Step = { text: string; code?: string }

function steps(agent: AgentId, base: string, token: string): Step[] {
  const mcp = `${base}/harness/mcp`
  const tok = token || '<your token>'
  switch (agent) {
    case 'claude':
      return [
        { text: 'In Claude, open Customize › Connectors and choose Add custom connector.' },
        { text: 'Name it ComfyUI Harness, and paste the server URL:', code: mcp },
        { text: 'Open Advanced settings, pick No sign-in, and add a request header:', code: `Authorization: Bearer ${tok}` },
        { text: 'Turn it on for a chat from the + menu. Duet uses the same connectors.' },
      ]
    case 'grok':
      return [
        { text: 'Ask Grok Bot in chat:', code: `Add an MCP server named "ComfyUI Harness" at ${mcp} (remote HTTPS) with an X-API-Key header.` },
        { text: 'On the approval card, check the URL and set the header value:', code: `X-API-Key: ${tok}` },
        { text: 'If it only takes a URL, use this one. The key then sits in the URL, so keep it private:', code: `${mcp}?key=${tok}` },
      ]
    case 'muse':
      return [
        { text: 'In Muse, open Settings › Connectors › Add custom connector (or ask Muse to add one), and paste:', code: mcp },
        { text: 'When it asks for a credential, use the X-API-Key header:', code: `X-API-Key: ${tok}` },
        { text: 'Paste the key into Muse’s credential prompt only, never into the chat. Meta doesn’t review custom connectors, so add only servers you run.' },
      ]
    case 'code':
      return [{ text: 'Run once in your project:', code: `claude mcp add --transport http comfyui ${mcp}${token ? ` --header "Authorization: Bearer ${token}"` : ''}` }]
    case 'cursor':
      return [
        {
          text: 'Add to .cursor/mcp.json:',
          code: JSON.stringify({ mcpServers: { comfyui: { url: mcp, ...(token ? { headers: { Authorization: `Bearer ${token}` } } : {}) } } }, null, 2),
        },
      ]
    case 'codex':
      return [
        {
          text: 'Add to ~/.codex/config.toml. Codex runs the stdio server, which talks to ComfyUI on your machine directly:',
          code: `[mcp_servers.comfyui]\ncommand = "uvx"\nargs = ["--from", "git+${REPO}", "comfyui-harness", "--comfy", "http://127.0.0.1:8188"]`,
        },
      ]
  }
}

function serve(token: string) {
  return [
    `export HARNESS_TOKEN=${token || '<your token>'}`,
    'python main.py &',
    'caddy run --config custom_nodes/comfyui-harness/deploy/Caddyfile &',
    'cloudflared tunnel --url http://localhost:8190',
  ].join('\n')
}

function newToken() {
  const b = new Uint8Array(24)
  crypto.getRandomValues(b)
  return Array.from(b, (x) => x.toString(16).padStart(2, '0')).join('')
}

function Copy({ text }: { text: string }) {
  const [done, setDone] = useState<'' | 'ok' | 'no'>('')
  return (
    <button
      type="button"
      className="cf-copy"
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(text)
          setDone('ok')
        } catch {
          setDone('no')
        }
        setTimeout(() => setDone(''), 1600)
      }}
    >
      {done === 'ok' ? 'Copied' : done === 'no' ? 'Select it' : 'Copy'}
    </button>
  )
}

function Snippet({ code }: { code: string }) {
  return (
    <div className="cf-code">
      <pre>{code}</pre>
      <Copy text={code} />
    </div>
  )
}

function Configurator() {
  const [agent, setAgent] = useState<AgentId>('claude')
  const [url, setUrl] = useState('')
  const [token, setToken] = useState('')
  const a = AGENTS.find((x) => x.id === agent)!
  const fallback = a.cloud ? `https://your-tunnel.trycloudflare.com` : 'http://127.0.0.1:8188'
  const base = (url.trim() || fallback).replace(/\/+$/, '').replace(/\/harness\/mcp$/, '')
  const list = useMemo(() => steps(agent, base, token.trim()), [agent, base, token])
  const insecure = a.cloud && /^http:\/\//.test(base)
  const port = a.cloud && /^https:\/\/[^/]+:\d+/.test(base)
  return (
    <div className="cf">
      <div className="cf-tabs" role="tablist" aria-label="Agent">
        {AGENTS.map((x) => (
          <button key={x.id} role="tab" type="button" aria-selected={x.id === agent} onClick={() => setAgent(x.id)}>
            {x.name}
          </button>
        ))}
      </div>
      <div className="cf-fields">
        <label>
          <span>{a.cloud ? 'Your public address' : 'Your ComfyUI'}</span>
          <input value={url} onChange={(e) => setUrl(e.target.value)} placeholder={fallback} spellCheck={false} inputMode="url" />
        </label>
        <label>
          <span>HARNESS_TOKEN {a.cloud ? '' : '(optional on localhost)'}</span>
          <div className="cf-token">
            <input value={token} onChange={(e) => setToken(e.target.value)} placeholder="Generate one, or paste yours" spellCheck={false} />
            <button type="button" className="cf-key" onClick={() => setToken(newToken())}>
              Generate
            </button>
          </div>
        </label>
      </div>
      {(insecure || port) && (
        <p className="cf-warn">
          {insecure ? 'Cloud agents need https://. Put a tunnel in front of ComfyUI first.' : 'Claude won’t connect to a URL with a port number. Use the tunnel’s plain https address.'}
        </p>
      )}
      {a.cloud && (
        <div className="cf-step cf-step--serve">
          <b>0</b>
          <div>
            <p>On the machine with the GPU, from the ComfyUI folder:</p>
            <Snippet code={serve(token.trim())} />
          </div>
        </div>
      )}
      {list.map((st, i) => (
        <div key={`${agent}-${i}`} className="cf-step">
          <b>{i + 1}</b>
          <div>
            <p>{st.text}</p>
            {st.code && <Snippet code={st.code} />}
          </div>
        </div>
      ))}
      <p className="cf-note">Everything here stays in your browser. The token is made on this page and sent nowhere.</p>
    </div>
  )
}

/* The page ------------------------------------------------------------- */

function Page() {
  const [progress, setProgress] = useState(0)
  useEffect(() => {
    const onScroll = () => {
      const max = document.documentElement.scrollHeight - innerHeight
      setProgress(max > 0 ? scrollY / max : 0)
    }
    onScroll()
    addEventListener('scroll', onScroll, { passive: true })
    const io = new IntersectionObserver((entries) => entries.forEach((e) => e.isIntersecting && e.target.setAttribute('data-in', '')), { threshold: 0.3 })
    document.querySelectorAll('.pg-scene').forEach((el) => io.observe(el))
    return () => {
      removeEventListener('scroll', onScroll)
      io.disconnect()
    }
  }, [])
  return (
    <>
      <header className="pg-bar">
        <a className="pg-logo" href="../">
          <span className="pg-eyes" aria-hidden>
            <i />
            <i />
          </span>
          harness
        </a>
        <span className="pg-bar__mid">connect an agent</span>
        <a className="pg-bar__link" href="#configure">
          Configure
        </a>
        <a className="pg-key" href={REPO}>
          GitHub
        </a>
        <span className="pg-progress" style={{ transform: `scaleX(${progress})` }} />
      </header>
      <main>
        {SCENES.map((s, i) => (
          <section key={s.id} id={s.id} className="pg-scene" data-side={i % 2 ? 'right' : 'left'}>
            <div className="pg-copy">
              <h2>{s.head}</h2>
              <p>{s.line}</p>
              {i === 0 && (
                <a className="pg-cta" href="#configure">
                  Set yours up
                </a>
              )}
            </div>
            <div className="pg-stage">
              <s.Stage />
            </div>
          </section>
        ))}
        <section id="configure" className="pg-scene pg-scene--cf">
          <div className="pg-copy">
            <h2>Configure yours here.</h2>
            <p>Pick your agent, paste your address, and copy each step. Cloud agents need step 0 first.</p>
          </div>
          <Configurator />
        </section>
      </main>
      <footer className="pg-foot">
        Menus for Claude, Grok Bot and Muse follow their public docs and guides as of December 2026, and may change; the tunnel address
        is a sample. A Cloudflare quick tunnel changes address each time it starts; use a named tunnel to keep one. Grok Bot, Muse,
        Claude and Duet are their makers’ products; this page isn’t made or endorsed by xAI, Meta, Anthropic or Comfy Org. Pictures by{' '}
        <a href="https://github.com/workingprototype/Fuobe">Fuobe</a>.
      </footer>
    </>
  )
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Page />
  </StrictMode>,
)
