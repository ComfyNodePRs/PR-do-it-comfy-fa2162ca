import {
  Badge,
  Bar,
  Button,
  Check,
  Collapse,
  Count,
  Meter,
  Phone,
  Prompt,
  Caret,
  Stage,
  States,
  Stamp,
  Thread,
  Bubble,
  Window,
  type Act,
  type Layout,
} from '../kit'
import type { ReactNode } from 'react'
import grid from './grid.json'
import './scenes.css'

// Every scene is one beat of the harness inside Claude Duet: the same person,
// the same four product photos, one thread. Duet speaks in plain text, the
// person in quiet gray bubbles; what the harness does arrives as cards in the
// thread. Yellow (the harness's colour) marks only what changed.

const img = (n: string) => `${import.meta.env.BASE_URL}img/${n}`
const PHOTOS = ['heel', 'bag', 'ring', 'perfume']

const W = 500
const H = 640
const COMPACT = { below: 460, width: 358, height: 540 }

function Duet({ layout, time = '9:41', children }: { layout: Layout; time?: string; children: ReactNode }) {
  return (
    <Phone width={layout === 'compact' ? 326 : 360} time={time} className="dp-phone">
      <div className="dp-head">
        <span className="dp-title">Duet</span>
      </div>
      <Thread app="chat" className="dp-thread">
        {children}
      </Thread>
    </Phone>
  )
}

// An earlier exchange, as filler: it fills the thread's top and rides up
function Past() {
  return (
    <>
      <div className="dp-past">
        <Bar w={120} h={26} r={13} tone={1} className="dp-past-q" />
        <Bar w="78%" h={7} r={4} tone={2} />
        <Bar w="90%" h={7} r={4} tone={2} />
        <Bar w="52%" h={7} r={4} tone={2} />
      </div>
      <div className="dp-past">
        <Bar w={150} h={26} r={13} tone={1} className="dp-past-q" />
        <Bar w="86%" h={7} r={4} tone={2} />
        <Bar w="64%" h={7} r={4} tone={2} />
      </div>
    </>
  )
}

// The line Claude apps draw when a connector's tool runs
function ToolLine({ tool, done }: { tool: string; done?: boolean }) {
  return (
    <div className="dp-tool">
      <span className="dp-tool__dot" data-done={done || undefined} />
      <span>ComfyUI Harness</span>
      <code>{tool}</code>
    </div>
  )
}

/* 1. Duet comes to you first ------------------------------------------- */

type S1 = { typing: boolean; photos: boolean; chips: boolean; picked: boolean; reply: boolean }
const s1i: S1 = { typing: true, photos: false, chips: false, picked: false, reply: false }
const s1p: S1 = { typing: false, photos: true, chips: true, picked: true, reply: true }

async function s1script(a: Act<S1>) {
  await a.wait(1300)
  a.put({ typing: false })
  await a.wait(700)
  a.put({ photos: true })
  await a.wait(600)
  a.put({ chips: true })
  await a.wait(1100)
  await a.click('make')
  a.put({ picked: true })
  await a.wait(500)
  a.put({ reply: true })
  await a.wait(2400)
}

export function FirstMessage() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={s1i} poster={s1p} script={s1script} play="once" cursor={{ at: { x: 420, y: 600 }, style: 'touch' }} className="dp">
      {(s, _r, layout) => (
        <Duet layout={layout} time="8:02">
          <Past />
          <Stamp>Today 8:02</Stamp>
          <Bubble from="them" typing={s.typing}>
            Four new product photos landed in your Drive. Want launch visuals made on your ComfyUI?
          </Bubble>
          <Collapse open={s.photos} reveal="drop" from="below">
            <div className="dp-photos">
              {PHOTOS.map((p) => (
                <img key={p} src={img(`${p}.webp`)} alt="" />
              ))}
            </div>
          </Collapse>
          <Collapse open={s.chips && !s.reply} reveal="drop" from="below">
            <div className="dp-chips">
              <span className="dp-chip" data-target="make" data-on={s.picked || undefined}>Make them</span>
              <span className="dp-chip">Not now</span>
            </div>
          </Collapse>
          {s.reply && <Bubble from="me">Make them. A turning clip of each, please.</Bubble>}
        </Duet>
      )}
    </Stage>
  )
}

/* 2. find: what fits the GPU ------------------------------------------- */

const RECIPES = [
  { name: 'Wan 2.2 image to video', gb: 24 },
  { name: 'LTX-2 image to video', gb: 32 },
  { name: 'LTX-2.5 distilled', gb: 24 },
  { name: 'Qwen-Image 2.1 edit', gb: 20 },
]
type S2 = { card: boolean; rows: number; judged: number; line: boolean }
const s2i: S2 = { card: false, rows: 0, judged: 0, line: false }
const s2p: S2 = { card: true, rows: 4, judged: 4, line: true }

async function s2script(a: Act<S2>) {
  await a.wait(700)
  a.put({ card: true })
  await a.wait(500)
  for (let i = 1; i <= 4; i++) {
    a.put({ rows: i })
    await a.wait(260)
  }
  await a.wait(500)
  for (let i = 1; i <= 4; i++) {
    a.put({ judged: i })
    await a.wait(420)
  }
  await a.wait(500)
  a.put({ line: true })
  await a.wait(2400)
}

export function FindScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={s2i} poster={s2p} script={s2script} play="once" className="dp">
      {(s, _r, layout) => (
        <Duet layout={layout}>
          <Past />
          <Bubble from="me">Make them. A turning clip of each, please.</Bubble>
          <Collapse open={s.card} reveal="drop" from="below">
            <div className="dp-a">
              <ToolLine tool="find" done={s.judged === 4} />
              <div className="dp-card">
                <div className="dp-card__head">
                  <span>Image to video</span>
                  <Badge>Your GPU · 24 GB</Badge>
                </div>
                {RECIPES.map((r, i) => {
                  const fits = r.gb <= 24
                  const judged = s.judged > i
                  return (
                    <Collapse key={r.name} open={s.rows > i}>
                      <div className="dp-recipe" data-out={(judged && !fits) || undefined}>
                        <span className="dp-recipe__name">{r.name}</span>
                        <span className="dp-recipe__gb">{r.gb} GB</span>
                        <span className="dp-recipe__fit">
                          <States
                            value={!judged ? 'wait' : fits ? 'fit' : 'no'}
                            align="end"
                            states={{
                              wait: <Bar w={34} h={7} r={4} tone={2} />,
                              fit: <Badge tone="success">Fits</Badge>,
                              no: <Badge>Too big</Badge>,
                            }}
                          />
                        </span>
                      </div>
                    </Collapse>
                  )
                })}
              </div>
            </div>
          </Collapse>
          <Collapse open={s.line} reveal="drop" from="below">
            <div className="dp-line">Wan 2.2 fits and is tested. I'll use that one.</div>
          </Collapse>
        </Duet>
      )}
    </Stage>
  )
}

/* 3. prepare: asks before it downloads --------------------------------- */

const MODELS = [
  { name: 'Wan 2.2 high noise 14B', gb: 14.29 },
  { name: 'Wan 2.2 low noise 14B', gb: 14.29 },
  { name: 'umT5 XXL text encoder', gb: 6.74 },
  { name: 'Wan VAE', gb: 0.25 },
]
const TOTAL = 35.6
type S3 = { card: boolean; phase: 'ask' | 'busy' | 'done'; got: number }
const s3i: S3 = { card: false, phase: 'ask', got: 0 }
const s3p: S3 = { card: true, phase: 'done', got: TOTAL }

async function s3script(a: Act<S3>) {
  await a.wait(600)
  a.put({ card: true })
  await a.wait(1600)
  await a.click('download')
  a.put({ phase: 'busy' })
  for (let i = 1; i <= 12; i++) {
    a.put({ got: Math.round(((TOTAL * i) / 12) * 10) / 10 })
    await a.wait(170)
  }
  await a.wait(250)
  a.put({ phase: 'done' })
  await a.wait(2600)
}

export function PrepareScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={s3i} poster={s3p} script={s3script} play="once" cursor={{ at: { x: 430, y: 610 }, style: 'touch' }} className="dp">
      {(s, _r, layout) => (
        <Duet layout={layout}>
          <Past />
          <div className="dp-line">Wan 2.2 fits and is tested. I'll use that one.</div>
          <Collapse open={s.card} reveal="drop" from="below">
            <div className="dp-a">
              <ToolLine tool="prepare" done={s.phase === 'done'} />
              <div className="dp-card">
                <div className="dp-card__title">Download 4 models into ComfyUI?</div>
                {MODELS.map((m) => (
                  <div className="dp-model" key={m.name}>
                    <span>{m.name}</span>
                    <span className="dp-recipe__gb">{m.gb.toFixed(1)} GB</span>
                  </div>
                ))}
                <div className="dp-progress" data-on={s.phase !== 'ask' || undefined}>
                  <Meter value={s.got / TOTAL} className="dp-meter" />
                  <span className="dp-progress__n">
                    <Count value={s.got} format={(n: number) => n.toFixed(1)} /> of {TOTAL} GB
                  </span>
                </div>
                <div className="dp-actions">
                  <span className="dp-btn dp-btn--quiet" data-gone={s.phase !== 'ask' || undefined}>Not now</span>
                  <span className="dp-btn" data-target="download" data-phase={s.phase}>
                    <States
                      value={s.phase}
                      states={{
                        ask: <>Download {TOTAL} GB</>,
                        busy: <>Downloading</>,
                        done: (
                          <>
                            <Check on size={15} /> Ready to run
                          </>
                        ),
                      }}
                    />
                  </span>
                </div>
              </div>
            </div>
          </Collapse>
        </Duet>
      )}
    </Stage>
  )
}

/* 4. presets: pick a shot by name -------------------------------------- */

const PRESETS = [
  { id: 'app-product-360', name: 'Product 360' },
  { id: 'app-packshot', name: 'Packshot' },
  { id: 'app-macroshot-product', name: 'Macro shot' },
  { id: 'app-giant-product', name: 'Giant product' },
]
type S4 = { card: boolean; pick: number | null; reply: boolean }
const s4i: S4 = { card: false, pick: null, reply: false }
const s4p: S4 = { card: true, pick: 0, reply: true }

async function s4script(a: Act<S4>) {
  await a.wait(600)
  a.put({ card: true })
  await a.wait(1700)
  await a.click('preset-0')
  a.put({ pick: 0 })
  await a.wait(700)
  a.put({ reply: true })
  await a.wait(2600)
}

export function PresetScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={s4i} poster={s4p} script={s4script} play="once" cursor={{ at: { x: 420, y: 610 }, style: 'touch' }} className="dp">
      {(s, _r, layout) => (
        <Duet layout={layout}>
          <Past />
          <Collapse open={s.card} reveal="drop" from="below">
            <div className="dp-a">
              <ToolLine tool="presets" done />
              <div className="dp-line">Models are in. Which shot for the heel?</div>
              <div className="dp-presets" data-answered={s.pick !== null || undefined}>
                {PRESETS.map((p, i) => (
                  <span key={p.id} className="dp-preset" data-target={`preset-${i}`} data-on={s.pick === i || undefined}>
                    <img src={img(`${p.id}.webp`)} alt="" />
                    <span className="dp-preset__name">
                      {p.name}
                      <span className="dp-preset__mark"><Check on={s.pick === i} size={14} /></span>
                    </span>
                  </span>
                ))}
              </div>
            </div>
          </Collapse>
          {s.reply && <Bubble from="me">Product 360, five seconds.</Bubble>}
        </Duet>
      )}
    </Stage>
  )
}

/* 5. run + check: the render lands in the thread ----------------------- */

type S5 = { card: boolean; phase: 'queued' | 'running' | 'done'; frame: number }
const s5i: S5 = { card: false, phase: 'queued', frame: 0 }
const s5p: S5 = { card: true, phase: 'done', frame: 81 }

async function s5script(a: Act<S5>) {
  await a.wait(600)
  a.put({ card: true })
  await a.wait(1400)
  a.put({ phase: 'running' })
  for (let f = 9; f <= 81; f += 9) {
    a.put({ frame: f })
    await a.wait(230)
  }
  await a.wait(300)
  a.put({ phase: 'done' })
  await a.wait(3200)
}

export function RunScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={s5i} poster={s5p} script={s5script} play="once" className="dp">
      {(s, _r, layout) => (
        <Duet layout={layout}>
          <Past />
          <Bubble from="me">Product 360, five seconds.</Bubble>
          <Collapse open={s.card} reveal="drop" from="below">
            <div className="dp-a">
              <ToolLine tool={s.phase === 'queued' ? 'run' : 'check'} done={s.phase === 'done'} />
              <div className="dp-job" data-phase={s.phase}>
                <div className="dp-job__media">
                  <img className="dp-job__still" src={img('heel.webp')} alt="" />
                  <img className="dp-job__clip" src={img(s.phase === 'done' ? 'heel-360.webp' : 'heel.webp')} alt="The heel turning on its stand" />
                </div>
                <div className="dp-job__foot">
                  <States
                    value={s.phase}
                    states={{
                      queued: <span className="dp-job__status">Queued, 2nd in line</span>,
                      running: (
                        <span className="dp-job__status">
                          Rendering frame <Count value={s.frame} /> of 81
                        </span>
                      ),
                      done: <span className="dp-job__status dp-job__status--done">heel_360_00001.mp4 · 5 s</span>,
                    }}
                  />
                  <Meter value={s.frame / 81} tone={s.phase === 'done' ? 'success' : 'accent'} className="dp-meter" />
                </div>
              </div>
            </div>
          </Collapse>
        </Duet>
      )}
    </Stage>
  )
}

/* 6. The gallery: many of one ------------------------------------------ */

type S6 = { focus: number }
const FOCI = [5, 9, 14]
async function s6script(a: Act<S6>) {
  for (const f of FOCI) {
    a.put({ focus: f })
    await a.wait(2200)
  }
}

export function GalleryScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ focus: FOCI[0]! }} poster={{ focus: FOCI[0]! }} script={s6script} play="once" className="dp dp-grid-stage">
      {(s) => (
        <div className="dp-grid">
          {(grid as { id: string; name: string }[]).map((g, i) => (
            <div key={g.id} className="dp-tile" data-on={s.focus === i || undefined}>
              <img src={img(`g-${g.id}.webp`)} alt={g.name} />
              <span className="dp-tile__cap">
                <b>{g.name}</b>
                <code>{g.id}</code>
              </span>
            </div>
          ))}
        </div>
      )}
    </Stage>
  )
}

/* 7. Same harness, every surface -------------------------------------- */

const LINES = [
  ['find(does: "i2v", max_vram_gb: 24)', 'wan22-i2v-14b'],
  ['prepare(recipe: "wan22-i2v-14b")', 'ready_to_run'],
  ['run(preset: "app-product-360", image)', 'job 7f3a'],
  ['check(job, wait: 300)', 'done · 5 s'],
]
type S7 = { lines: number; phone: boolean }
async function s7script(a: Act<S7>) {
  await a.wait(600)
  for (let i = 1; i <= LINES.length; i++) {
    a.put({ lines: i })
    await a.wait(700)
  }
  await a.wait(400)
  a.put({ phone: true })
  await a.wait(2600)
}

export function SurfacesScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ lines: 0, phone: false }} poster={{ lines: 4, phone: true }} script={s7script} play="once" className="dp dp-surf">
      {(s, _r, layout) => (
        <>
          <Window chrome="terminal" title="launch — claude" className="dp-term">
            <Prompt path="~/launch">claude</Prompt>
            <div className="dp-term__ask">&gt; turn heel.jpg into a 360 clip</div>
            {LINES.map(([call, out], i) => (
              <Collapse key={call} open={s.lines > i}>
                <div className="dp-term__row">
                  <span className="dim">{call}</span>
                  <span className={i === LINES.length - 1 ? 'ok' : ''}>{out}</span>
                </div>
              </Collapse>
            ))}
            <Prompt path="~/launch">
              <Caret />
            </Prompt>
          </Window>
          <div className="dp-sat" data-on={s.phone || undefined}>
            <Phone width={layout === 'compact' ? 180 : 230} className="dp-sat__phone" status={false} island>
              <div className="dp-sat__body">
                <span className="dp-sat__title">Duet</span>
                <img src={img('heel-360.webp')} alt="" />
                <Bar w="80%" h={7} r={4} tone={2} />
                <Bar w="56%" h={7} r={4} tone={2} />
              </div>
            </Phone>
          </div>
        </>
      )}
    </Stage>
  )
}

/* 8. Tomorrow: the morning brief (bookend of scene 1) ------------------ */

const BRIEF = [
  { text: 'Product 360 for all four photos', thumbs: ['heel', 'bag', 'ring', 'perfume'] },
  { text: 'Macro shot of the ring', thumbs: ['ring'] },
  { text: 'Saved to Drive, in Launch', thumbs: [] },
]
type S8 = { typing: boolean; ticks: number }
async function s8script(a: Act<S8>) {
  await a.wait(1200)
  a.put({ typing: false })
  await a.wait(700)
  for (let i = 1; i <= 3; i++) {
    a.put({ ticks: i })
    await a.wait(600)
  }
  await a.wait(2600)
}

export function BriefScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ typing: true, ticks: 0 }} poster={{ typing: false, ticks: 3 }} script={s8script} play="once" className="dp">
      {(s, _r, layout) => (
        <Duet layout={layout} time="8:01">
          <Past />
          <Stamp>Tomorrow 8:00</Stamp>
          <Bubble from="them" typing={s.typing}>
            Good morning. Your ComfyUI worked overnight:
          </Bubble>
          <Collapse open={!s.typing} reveal="drop" from="below">
            <div className="dp-card dp-brief">
              {BRIEF.map((b, i) => (
                <div key={b.text} className="dp-brief__row" data-on={s.ticks > i || undefined}>
                  <Check on={s.ticks > i} size={16} />
                  <span className="dp-brief__text">{b.text}</span>
                  <span className="dp-brief__thumbs">
                    {b.thumbs.map((t) => (
                      <img key={t} src={img(`${t}.webp`)} alt="" />
                    ))}
                  </span>
                </div>
              ))}
            </div>
          </Collapse>
        </Duet>
      )}
    </Stage>
  )
}
