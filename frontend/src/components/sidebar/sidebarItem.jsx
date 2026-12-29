export default function SidebarItem({ icon, label, active = false, onClick, badge = 0 }) {
  return (
    <button type="button" className={`sidebar-item ${active ? 'active' : ''}`} onClick={onClick}>
      <span className="sidebar-item-icon">{icon}</span>
      <span>{label}</span>
      {badge > 0 && <small className="sidebar-badge">{badge > 9 ? '9+' : badge}</small>}
      {active && <span className="active-indicator" />}
    </button>
  )
}
