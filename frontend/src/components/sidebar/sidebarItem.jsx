export default function SidebarItem({ icon, label, active = false, onClick }) {
  return <button type="button" className={`sidebar-item ${active ? 'active' : ''}`} onClick={onClick}>
    <span className="sidebar-item-icon">{icon}</span><span>{label}</span>
    {active && <span className="active-indicator" />}
  </button>
}
