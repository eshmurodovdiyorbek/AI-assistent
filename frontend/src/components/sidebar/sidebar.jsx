import SidebarItem from './SidebarItem'
import './Sidebar.css'

const items = [
  { label: 'Chat', icon: '◉' },
  { label: 'Dashboard', icon: '▦' },
  { label: 'Tasks', icon: '✓' },
  { label: 'Calendar', icon: '▣' },
  { label: 'Notes', icon: '▤' },
  { label: 'Integrations', icon: '⌘' },
  { label: 'Notifications', icon: '♧' },
]

export default function Sidebar({ activePage = 'Chat', onNavigate = () => {}, user, onLogout, unreadCount = 0 }) {
  const initials = (user?.full_name || 'D').split(' ').map((part) => part[0]).slice(0, 2).join('').toUpperCase()
  return (
    <aside className="sidebar">
      <div className="sidebar-brand"><div className="brand-mark">✦</div><div><strong>Diyorbek AI</strong><span>Personal Assistant</span></div></div>
      <div className="sidebar-label">MENU</div>
      <nav className="sidebar-nav" aria-label="Main navigation">
        {items.map((item) => <SidebarItem key={item.label} icon={item.icon} label={item.label} active={activePage === item.label} onClick={() => onNavigate(item.label)} badge={item.label === 'Notifications' ? unreadCount : 0} />)}
      </nav>
      <div className="sidebar-bottom">
        <SidebarItem icon="⚙" label="Settings" active={activePage === 'Settings'} onClick={() => onNavigate('Settings')} />
        <div className="sidebar-account"><div className="account-avatar">{initials}</div><div><strong>{user?.full_name || 'User'}</strong><span>{user?.email || 'Personal Account'}</span></div><button className="account-logout" type="button" title="Log out" onClick={onLogout}>↗</button></div>
      </div>
      <div className="sidebar-footnote">PERSONAL AI WORKSPACE</div>
    </aside>
  )
}
