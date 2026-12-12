import { StrictMode, useEffect, useState, type ComponentType } from 'react'
import { createRoot } from 'react-dom/client'
import { BriefScene, FindScene, FirstMessage, GalleryScene, PrepareScene, PresetScene, RunScene, SurfacesScene } from './scenes'
import './page.css'

type Scene = { id: string; head: string; line: string; Stage: ComponentType; tool?: string; extra?: 'install' }

const SCENES: Scene[] = [
  { id: 'first', head: 'Your studio texts you first.', line: 'Duet spots new product photos in your Drive and offers to make launch visuals on your own ComfyUI.', Stage: FirstMessage },
  { id: 'find', tool: 'find', head: 'It only picks what your GPU can run.', line: '284 tested recipes, checked against your card before anything downloads.', Stage: FindScene },
  { id: 'prepare', tool: 'prepare', head: 'It asks before it downloads.', line: 'Every file, its size and its source. Nothing moves until you tap.', Stage: PrepareScene },
  { id: 'presets', tool: 'presets', head: 'Pick a shot by name.', line: '497 presets: camera moves, effects and one-job apps, each tuned on a tested graph.', Stage: PresetScene },
  { id: 'run', tool: 'run · check', head: 'It renders, and watches the queue.', line: 'The graph fills itself in, ComfyUI does the work, and the clip lands in the thread.', Stage: RunScene },
  { id: 'gallery', head: 'One ask, a whole launch.', line: 'Every tile is a preset you can ask for. All of them came from the same graphs.', Stage: GalleryScene },
  { id: 'surfaces', head: 'Same harness, every surface.', line: 'The calls Duet made work the same from Claude Code, Codex, your editor or a script.', Stage: SurfacesScene },
  { id: 'brief', head: 'Tomorrow, it’s in your brief.', line: 'Your GPU works overnight, and Duet tells you what it made.', Stage: BriefScene, extra: 'install' },
]

const INSTALL = 'cd ComfyUI/custom_nodes && git clone https://github.com/saitec/comfyui-harness'

function Install() {
  const [done, setDone] = useState(false)
  return (
    <div className="pg-install">
      <code>{INSTALL}</code>
      <button
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(INSTALL)
            setDone(true)
            setTimeout(() => setDone(false), 1600)
          } catch {}
        }}
      >
        {done ? 'Copied' : 'Copy'}
      </button>
    </div>
  )
}

// Measures its slot so each stage is drawn at the width it is shown
function Slot({ Stage }: { Stage: ComponentType }) {
  return (
    <div className="pg-stage">
      <Stage />
    </div>
  )
}

function Page() {
  const [progress, setProgress] = useState(0)
  useEffect(() => {
    const onScroll = () => {
      const max = document.documentElement.scrollHeight - innerHeight
      setProgress(max > 0 ? scrollY / max : 0)
    }
    onScroll()
    addEventListener('scroll', onScroll, { passive: true })
    const io = new IntersectionObserver(
      (entries) => entries.forEach((e) => e.isIntersecting && e.target.setAttribute('data-in', '')),
      { threshold: 0.35 },
    )
    document.querySelectorAll('.pg-scene').forEach((el) => io.observe(el))
    return () => {
      removeEventListener('scroll', onScroll)
      io.disconnect()
    }
  }, [])
  return (
    <>
      <header className="pg-bar">
        <a className="pg-logo" href="https://github.com/saitec/comfyui-harness">
          <span className="pg-eyes" aria-hidden>
            <i />
            <i />
          </span>
          harness
        </a>
        <span className="pg-bar__mid">inside Claude Duet</span>
        <a className="pg-key" href="https://github.com/saitec/comfyui-harness">GitHub</a>
        <span className="pg-progress" style={{ transform: `scaleX(${progress})` }} />
      </header>
      <main>
        {SCENES.map((s, i) => (
          <section key={s.id} id={s.id} className="pg-scene" data-side={i % 2 ? 'right' : 'left'}>
            <div className="pg-copy">
              <h2>{s.head}</h2>
              <p>{s.line}</p>
              {s.extra === 'install' && <Install />}
            </div>
            <Slot Stage={s.Stage} />
          </section>
        ))}
      </main>
      <footer className="pg-foot">
        A concept. Claude Duet runs connectors and plugins from the Claude Marketplace; this shows the harness as one of them.
        Duet works from the cloud, so your ComfyUI would need to be reachable with <code>HARNESS_TOKEN</code> set.
        Pictures were rendered on ComfyUI by <a href="https://github.com/workingprototype/Fuobe">Fuobe</a>. Not made or endorsed by Anthropic or Comfy Org.
      </footer>
    </>
  )
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Page />
  </StrictMode>,
)
