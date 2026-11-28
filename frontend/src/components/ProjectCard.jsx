import { navigate } from '../hooks.js'
import { fmtMusd } from '../hooks.js'
import TrlBadge from './TrlBadge.jsx'

export default function ProjectCard({ project }) {
  return (
    <div className="project-card" onClick={() => navigate(`#/project/${project.id}`)} style={{ cursor: 'pointer' }}>
      <div className="pc-top">
        <div>
          <div className="pc-name">{project.name}</div>
          <div className="pc-code">{project.code}</div>
        </div>
        <TrlBadge trl={project.trl} />
      </div>
      <div className="row">
        <span className="chip">{project.region}</span>
        <span className="chip">{project.product}</span>
        <span className="chip status-chip">{project.status}</span>
      </div>
      <div className="pc-desc">{project.description}</div>
      <div className="pc-stats">
        <div className="pc-stat">
          <div className="v">{fmtMusd(project.capexMusd)}</div>
          <div className="l">CAPEX</div>
        </div>
        <div className="pc-stat">
          <div className="v">{project.capacityKtpa.toLocaleString()} ktpa</div>
          <div className="l">Capacity</div>
        </div>
        <div className="pc-stat">
          <div className="v">${project.basePriceUsdT}/t</div>
          <div className="l">Base price</div>
        </div>
        <div className="pc-stat">
          <div className="v">{project.lifetimeYears} y</div>
          <div className="l">Horizon</div>
        </div>
      </div>
      <div className="pc-footer">
        <span className="muted small">Feedstock: {project.feedstock}</span>
        <a href={`#/project/${project.id}`} onClick={(e) => e.stopPropagation()}>
          Open →
        </a>
      </div>
    </div>
  )
}
