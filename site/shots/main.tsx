import { StrictMode, type ComponentType } from 'react'
import { createRoot } from 'react-dom/client'
import { BriefScene, FindScene, FirstMessage, GalleryScene, PrepareScene, PresetScene, RunScene, SurfacesScene } from '../duet/scenes'
import { ClaudeScene, EveryScene, GrokScene, MuseScene, ServeScene } from '../connect/scenes'
import { RecoverScene, SnapScene } from './extra'

// One stage per page, at its design size, for recording GIFs: ?s=<id>
export const SHOTS: Record<string, ComponentType> = {
  'duet-first': FirstMessage,
  'duet-find': FindScene,
  'duet-prepare': PrepareScene,
  'duet-presets': PresetScene,
  'duet-run': RunScene,
  'duet-gallery': GalleryScene,
  'duet-surfaces': SurfacesScene,
  'duet-brief': BriefScene,
  'connect-every': EveryScene,
  'connect-serve': ServeScene,
  'connect-claude': ClaudeScene,
  'connect-grok': GrokScene,
  'connect-muse': MuseScene,
  'grid-snap': SnapScene,
  'recover': RecoverScene,
}

const id = new URLSearchParams(location.search).get('s') ?? ''
const Shot = SHOTS[id]
;(window as any).__shots = Object.keys(SHOTS)

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <div id="shot" style={{ width: 500, background: '#fff' }}>{Shot ? <Shot /> : <p>Unknown shot: {id}</p>}</div>
  </StrictMode>,
)
