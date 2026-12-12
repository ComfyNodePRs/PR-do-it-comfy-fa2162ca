import { Badge, Bar, Button, Caret, Collapse, Field, Phone, Prompt, Stage, States, Toggle, Window, type Act } from '../kit'
import './scenes.css'

// How the harness gets into cloud agents: Claude (and Duet), Grok Bot and
// Muse. Each beat is the agent's own setup step drawn plainly, with no
// product logos: the words carry the name. Yellow marks what you added.

const W = 500
const H = 640
const COMPACT = { below: 460, width: 358, height: 540 }

export const URL_HOST = 'quiet-fox-ridge.trycloudflare.com'
const MCP = `https://${URL_HOST}/harness/mcp`
const TOOLS = ['find', 'describe', 'prepare', 'run', 'check', 'presets']

function Tools({ on }: { on: boolean }) {
  return (
    <div className="cx-tools" data-on={on || undefined}>
      {TOOLS.map((t, i) => (
        <code key={t} style={{ transitionDelay: `${i * 70}ms` }}>
          {t}
        </code>
      ))}
    </div>
  )
}

/* 1. One server, every agent (the hero) -------------------------------- */

const AGENTS = [
  { name: 'Claude', via: 'Custom connector' },
  { name: 'Grok Bot', via: 'MCP server' },
  { name: 'Muse', via: 'Custom connector' },
]
type E = { shown: number; done: number }
async function everyScript(a: Act<E>) {
  await a.wait(500)
  for (let i = 1; i <= 3; i++) {
    a.put({ shown: i })
    await a.wait(650)
  }
  for (let i = 1; i <= 3; i++) {
    a.put({ done: i })
    await a.wait(420)
  }
  await a.wait(2600)
}

export function EveryScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ shown: 0, done: 0 }} poster={{ shown: 3, done: 3 }} script={everyScript} play="once" className="cx cx-every">
      {(s) => (
        <div className="cx-stack">
          {AGENTS.map((g, i) => (
            <div key={g.name} className="cx-agent" data-on={s.shown > i || undefined}>
              <div className="cx-agent__head">
                <span className="cx-agent__name">{g.name}</span>
                <span className="cx-agent__via">{g.via}</span>
              </div>
              <div className="cx-agent__ask">
                <Bar w={130} h={24} r={12} tone={1} />
              </div>
              <div className="cx-call">
                <span className="cx-dot" data-done={s.done > i || undefined} />
                <span>ComfyUI Harness</span>
                <code>find</code>
              </div>
              <div className="cx-result">
                <span>wan22-i2v-14b</span>
                <span className="cx-result__gb">24 GB</span>
                <Badge tone="success">Fits</Badge>
              </div>
              <Bar w="72%" h={7} r={4} tone={2} />
            </div>
          ))}
        </div>
      )}
    </Stage>
  )
}

/* 2. A safe public address ------------------------------------------- */

const SERVE: { path: string; cmd: string; out?: string; tone?: 'url' | 'ok' | 'dim' }[] = [
  { path: '~/ComfyUI', cmd: 'export HARNESS_TOKEN=$(openssl rand -hex 24)' },
  { path: '~/ComfyUI', cmd: 'python main.py &' },
  { path: '~/ComfyUI', cmd: 'caddy run --config deploy/Caddyfile &', out: 'only /harness/mcp gets through', tone: 'dim' },
  { path: '~/ComfyUI', cmd: 'cloudflared tunnel --url http://localhost:8190', out: `https://${URL_HOST}`, tone: 'url' },
  { path: '~/ComfyUI', cmd: "curl -s $URL/harness/status | jq '{ready, token}'", out: '{ "ready": 187, "token": true }', tone: 'ok' },
  { path: '~/ComfyUI', cmd: "curl -so /dev/null -w '%{http_code}' $URL/prompt", out: '404', tone: 'ok' },
]
async function serveScript(a: Act<{ n: number }>) {
  await a.wait(400)
  for (let i = 1; i <= SERVE.length; i++) {
    a.put({ n: i })
    await a.wait(i === 4 ? 1100 : 750)
  }
  await a.wait(2400)
}

export function ServeScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ n: 0 }} poster={{ n: SERVE.length }} script={serveScript} play="once" className="cx">
      {(s) => (
        <Window chrome="terminal" title="ComfyUI — zsh" className="cx-term">
          {SERVE.map((l, i) => (
            <Collapse key={i} open={s.n > i}>
              <div className="cx-term__step">
                <Prompt path={l.path}>{l.cmd}</Prompt>
                {l.out && (
                  <div className={`cx-term__out ${l.tone ?? ''}`}>
                    {l.tone === 'url' ? <mark>{l.out}</mark> : l.out}
                  </div>
                )}
              </div>
            </Collapse>
          ))}
          <Prompt path="~/ComfyUI">
            <Caret />
          </Prompt>
        </Window>
      )}
    </Stage>
  )
}

/* 3. Claude: one custom connector ------------------------------------ */

type C = { url: string; focus: '' | 'url'; adv: boolean; added: boolean; tools: boolean }
const cInit: C = { url: '', focus: '', adv: false, added: false, tools: false }
const cPoster: C = { url: MCP, focus: '', adv: true, added: false, tools: false }

async function claudeScript(a: Act<C>) {
  await a.wait(500)
  await a.click('url')
  a.put({ focus: 'url' })
  await a.type('url', MCP, { interval: 18 })
  a.put({ focus: '' })
  await a.wait(300)
  await a.click('adv')
  a.put({ adv: true })
  await a.wait(900)
  await a.click('add')
  a.put({ added: true })
  await a.wait(700)
  a.put({ tools: true })
  await a.wait(2600)
}

export function ClaudeScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={cInit} poster={cPoster} script={claudeScript} play="once" cursor={{ at: { x: 440, y: 600 }, style: 'arrow' }} className="cx">
      {(s) => (
        <Window title="Settings" className="cx-win">
          <div className="cx-pane">
            <div className="cx-pane__title">Connectors</div>
            <Collapse open={s.added} reveal="drop">
              <div className="cx-added">
                <div className="cx-added__row">
                  <span className="cx-mark" />
                  <span className="cx-added__name">ComfyUI Harness</span>
                  <Badge>Custom</Badge>
                  <Toggle on />
                </div>
                <Tools on={s.tools} />
              </div>
            </Collapse>
            <Collapse open={!s.added}>
              <div className="cx-form">
                <div className="cx-form__title">Add custom connector</div>
                <Field label="Name" value="ComfyUI Harness" />
                <Field label="Remote MCP server URL" value={s.url} placeholder="https://" focused={s.focus === 'url'} box={{ 'data-target': 'url', 'data-cursor': 'ibeam' }} />
                <div className="cx-adv" data-target="adv" data-cursor="pointer" data-open={s.adv || undefined}>
                  Advanced settings <span className="cx-chev">›</span>
                </div>
                <Collapse open={s.adv}>
                  <div className="cx-adv__body">
                    <div className="cx-seg">
                      <span>OAuth</span>
                      <span data-on>No sign-in</span>
                    </div>
                    <div className="cx-header">
                      <span className="cx-header__k">Authorization</span>
                      <span className="cx-header__v">Bearer ••••••••••••</span>
                    </div>
                  </div>
                </Collapse>
                <div className="cx-form__actions">
                  <Button>Cancel</Button>
                  <Button variant="primary" className="cx-black" data-target="add">
                    Add
                  </Button>
                </div>
              </div>
            </Collapse>
            {[120, 96, 140, 84, 110, 128].map((w, i) => (
              <div key={i} className="cx-filler">
                <Bar w={22} h={22} r={6} tone={1} />
                <Bar w={w} h={8} r={4} tone={2} />
                <Toggle on={i % 3 === 0} />
              </div>
            ))}
          </div>
        </Window>
      )}
    </Stage>
  )
}

/* 4. Grok Bot: ask in chat, approve the card -------------------------- */

type G = { ask: boolean; card: boolean; saved: boolean; reply: boolean }
async function grokScript(a: Act<G>) {
  await a.wait(500)
  a.put({ ask: true })
  await a.wait(1000)
  a.put({ card: true })
  await a.wait(1300)
  await a.click('save')
  a.put({ saved: true })
  await a.wait(700)
  a.put({ reply: true })
  await a.wait(2600)
}

export function GrokScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} theme="dark" initial={{ ask: false, card: false, saved: false, reply: false }} poster={{ ask: true, card: true, saved: true, reply: true }} script={grokScript} play="once" cursor={{ at: { x: 440, y: 610 }, style: 'arrow' }} className="cx cx-dark">
      {(s) => (
        <Window title="Grok Bot" className="cx-win cx-win--dark">
          <div className="cx-chat">
            <div className="cx-past">
              <Bar w={170} h={26} r={13} tone={1} className="cx-past__me" />
              <Bar w="80%" h={7} r={4} tone={2} />
              <Bar w="58%" h={7} r={4} tone={2} />
            </div>
            <Collapse open={s.ask} reveal="drop" from="below">
              <div className="cx-me">
                Add my ComfyUI as an MCP server: <b>{URL_HOST}/harness/mcp</b>, key in the X-API-Key header.
              </div>
            </Collapse>
            <Collapse open={s.card} reveal="drop" from="below">
              <div className="cx-approve">
                <div className="cx-approve__title">Add MCP server?</div>
                <dl>
                  <dt>Name</dt>
                  <dd>ComfyUI Harness</dd>
                  <dt>Type</dt>
                  <dd>Remote HTTPS</dd>
                  <dt>URL</dt>
                  <dd className="cx-trunc">{MCP}</dd>
                  <dt>Header</dt>
                  <dd>X-API-Key: ••••••••</dd>
                </dl>
                <div className="cx-form__actions">
                  <Button>Cancel</Button>
                  <Button variant="primary" className="cx-yellow" data-target="save">
                    <States value={s.saved ? 'b' : 'a'} states={{ a: 'Save', b: 'Saved' }} />
                  </Button>
                </div>
              </div>
            </Collapse>
            <Collapse open={s.reply} reveal="drop" from="below">
              <div className="cx-bot">
                Connected. Six tools from your ComfyUI:
                <Tools on={s.reply} />
              </div>
            </Collapse>
          </div>
        </Window>
      )}
    </Stage>
  )
}

/* 5. Muse: Connectors, then the credential prompt --------------------- */

type M = { step: 0 | 1 | 2 | 3; url: string; focus: boolean }
async function museScript(a: Act<M>) {
  await a.wait(500)
  await a.click('addc')
  a.put({ step: 1 })
  await a.wait(500)
  a.put({ focus: true })
  await a.type('url', MCP, { interval: 16 })
  a.put({ focus: false })
  await a.click('next')
  a.put({ step: 2 })
  await a.wait(1100)
  await a.click('connect')
  a.put({ step: 3 })
  await a.wait(2800)
}

export function MuseScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ step: 0, url: '', focus: false }} poster={{ step: 3, url: MCP, focus: false }} script={museScript} play="once" cursor={{ at: { x: 430, y: 610 }, style: 'touch' }} className="cx">
      {(s, _r, layout) => (
        <Phone width={layout === 'compact' ? 326 : 360} className="cx-phone">
          <div className="cx-m">
            <div className="cx-m__head">
              <span className="cx-m__back">‹ Settings</span>
              <span className="cx-m__title">Connectors</span>
            </div>
            <div className="cx-m__list">
              {[110, 84].map((w, i) => (
                <div key={i} className="cx-m__row">
                  <Bar w={30} h={30} r={8} tone={1} />
                  <Bar w={w} h={9} r={4} tone={2} />
                  <Toggle on={i === 0} />
                </div>
              ))}
              <Collapse open={s.step === 3} reveal="drop">
                <div className="cx-m__row cx-m__row--new">
                  <span className="cx-mark cx-mark--lg" />
                  <span className="cx-m__name">
                    ComfyUI Harness
                    <small>Connected · 6 tools</small>
                  </span>
                  <Toggle on />
                </div>
              </Collapse>
              <div className="cx-m__add" data-target="addc" data-cursor="pointer">
                + Add custom connector
              </div>
            </div>
            <div className="cx-sheet" data-on={s.step === 1 || s.step === 2 || undefined}>
              <States
                value={s.step === 2 ? 'key' : 'url'}
                align="start"
                className="cx-states"
                states={{
                  url: <div className="cx-sheet__body">
                    <div className="cx-sheet__title">Custom connector</div>
                    <Field label="Server URL" value={s.url} placeholder="https://" focused={s.focus} />
                    <Button variant="primary" size="large" className="cx-black cx-wide" data-target="next">
                      Continue
                    </Button>
                  </div>,
                  key: <div className="cx-sheet__body">
                    <div className="cx-sheet__title">This server needs a key</div>
                    <Field label="Header" value="X-API-Key" />
                    <Field label="Key" value="0f3c9a71e2b84d6a" password />
                    <Button variant="primary" size="large" className="cx-black cx-wide" data-target="connect">
                      Connect
                    </Button>
                  </div>,
                }}
              />
            </div>
          </div>
        </Phone>
      )}
    </Stage>
  )
}
