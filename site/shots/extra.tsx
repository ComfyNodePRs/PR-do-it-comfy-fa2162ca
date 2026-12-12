import { Badge, Caret, Collapse, Count, Prompt, Stage, Window, type Act } from '../kit'
import './extra.css'

// Two mechanisms, with the harness's own numbers (compose.py on
// wan22-i2v-14b) and its own failure message (tools.py).

const W = 500
const H = 640
const COMPACT = { below: 460, width: 358, height: 540 }

/* It keeps every value on the model's grid --------------------------- */

const SNAPS = [
  { ask: 'duration: 7.3', key: 'frames', from: 81, to: 117, why: '4n + 1' },
  { ask: 'duration: 10', key: 'frames', from: 117, to: 121, why: 'max 121' },
  { ask: 'aspect_ratio: "21:9", resolution: "720p"', key: 'width', from: 640, to: 1280, why: 'on the 16 grid', pair: { key: 'height', from: 640, to: 544 } },
]
type S = { n: number; done: number }
async function snapScript(a: Act<S>) {
  await a.wait(500)
  for (let i = 1; i <= SNAPS.length; i++) {
    a.put({ n: i })
    await a.wait(700)
    a.put({ done: i })
    await a.wait(1100)
  }
  await a.wait(2200)
}

export function SnapScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ n: 0, done: 0 }} poster={{ n: 3, done: 3 }} script={snapScript} play="once" className="xs">
      {(s) => (
        <div className="xs-card">
          <div className="xs-card__head">
            <span className="xs-mark" />
            <span>
              <b>wan22-i2v-14b</b>
              <small>Wan 2.2 image to video · 16 fps · 720p tested</small>
            </span>
          </div>
          <div className="xs-cols">
            <span>The agent asks</span>
            <span>The graph gets</span>
          </div>
          {SNAPS.map((r, i) => (
            <div key={r.ask} className="xs-row" data-on={s.n > i || undefined} data-done={s.done > i || undefined}>
                <code className="xs-ask">{r.ask}</code>
                <span className="xs-arrow">→</span>
                <span className="xs-got">
                  <span>
                    {r.key} <Count value={s.done > i ? r.to : r.from} />
                  </span>
                  {r.pair && (
                    <span>
                      {r.pair.key} <Count value={s.done > i ? r.pair.to : r.pair.from} />
                    </span>
                  )}
                  <Badge tone={s.done > i ? 'accent' : 'neutral'}>{r.why}</Badge>
                </span>
            </div>
          ))}
          <div className="xs-foot">Trained sizes, the frame grid and the limits come from the recipe card. The agent never has to know them.</div>
        </div>
      )}
    </Stage>
  )
}

/* When a run fails, it says why -------------------------------------- */

type R = { n: number }
const STEPS = 7
async function recoverScript(a: Act<R>) {
  await a.wait(400)
  for (let i = 1; i <= STEPS; i++) {
    a.put({ n: i })
    await a.wait(i === 3 ? 1500 : 850)
  }
  await a.wait(2400)
}

export function RecoverScene() {
  return (
    <Stage width={W} height={H} compact={COMPACT} initial={{ n: 0 }} poster={{ n: STEPS }} script={recoverScript} play="once" className="xs">
      {(s) => (
        <Window chrome="terminal" title="launch — claude" className="xs-term">
          <Prompt path="~/launch">claude</Prompt>
          <div className="xs-ask-line">&gt; make the heel turn, 720p, ten seconds</div>
          <Collapse open={s.n >= 1}>
            <div className="xs-call">
              <span className="dim">run(recipe: "wan22-i2v-14b", resolution: "720p", duration: 10)</span>
              <span>⎿ job 3c1e</span>
            </div>
          </Collapse>
          <Collapse open={s.n >= 2}>
            <div className="xs-call">
              <span className="dim">check(job, wait: 300)</span>
              <span className="xs-err">⎿ failed: WanImageToVideo failed: CUDA out of memory. Try a smaller resolution or duration, or a recipe with less VRAM.</span>
            </div>
          </Collapse>
          <Collapse open={s.n >= 3}>
            <div className="xs-say">● Out of memory on this 16 GB card. Same shot at 480p, five seconds.</div>
          </Collapse>
          <Collapse open={s.n >= 4}>
            <div className="xs-call">
              <span className="dim">run(recipe: "wan22-i2v-14b", resolution: "480p", duration: 5)</span>
              <span>⎿ job 3c1f</span>
            </div>
          </Collapse>
          <Collapse open={s.n >= 5}>
            <div className="xs-call">
              <span className="dim">check(job, wait: 300, save_to: "./out")</span>
              <span className="ok">⎿ done · ./out/heel_00001.mp4 · 848×480 · 81 frames</span>
            </div>
          </Collapse>
          <Collapse open={s.n >= 6}>
            <div className="xs-say">● Done. Want the 720p one on a bigger GPU later?</div>
          </Collapse>
          <Collapse open={s.n >= 7}>
            <Prompt path="~/launch">
              <Caret />
            </Prompt>
          </Collapse>
        </Window>
      )}
    </Stage>
  )
}
