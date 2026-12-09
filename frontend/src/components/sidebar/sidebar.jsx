import SidebarItem from './SidebarItem'
import './Sidebar.css'

const items = [
  { label: 'Chat', icon: '◉' },
  { label: 'Dashboard', icon: '▦' },
  { label: 'Tasks', icon: '✓' },
  { label: 'Calendar', icon: '▣' },
  { label: 'Notes', icon: '▤' },
  { label: 'Integrations', icon: '⌘' },
]

export default function Sidebar({ activePage = 'Chat', onNavigate = () => {} }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-mark">✦</div>
        <div><strong>Diyorbek AI</strong><span>Personal Assistant</span></div>
      </div>
      <div className="sidebar-label">MENU</div>
      <nav className="sidebar-nav" aria-label="Main navigation">
        {items.map(item => <SidebarItem key={item.label} icon={item.icon} label={item.label} active={activePage === item.label} onClick={() => onNavigate(item.label)} />)}
      </nav>
      <div className="sidebar-bottom">
        <SidebarItem icon="⚙" label="Settings" active={activePage === 'Settings'} onClick={() => onNavigate('Settings')} />
        <div className="sidebar-account"><div className="account-avatar">D</div><div><strong>Diyorbek</strong><span>Personal Account</span></div><span className="account-dots">···</span></div>
      </div>
      <div className="sidebar-footnote">PERSONAL AI WORKSPACE</div>
    </aside>
  )
}
