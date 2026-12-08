
import { useState } from "react";
import SidebarItem from "./SidebarItem";
import "./Sidebar.css";

function Sidebar() {
  const [activeItem, setActiveItem] = useState("Chat");

  const menuItems = [
    { icon: "💬", label: "Chat" },
    { icon: "📊", label: "Dashboard" },
    { icon: "✓", label: "Tasks" },
    { icon: "📅", label: "Calendar" },
    { icon: "📝", label: "Notes" },
    { icon: "🔗", label: "Integrations" },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-icon">✦</div>
        <div>
          <h2>Diyorbek AI</h2>
          <span>Personal Assistant</span>
        </div>
      </div>

      <div className="sidebar-section">
        <p className="sidebar-heading">MENU</p>

        <nav className="sidebar-navigation">
          {menuItems.map((item) => (
            <SidebarItem
              key={item.label}
              icon={item.icon}
              label={item.label}
              active={activeItem === item.label}
              onClick={() => setActiveItem(item.label)}
            />
          ))}
        </nav>
      </div>

      <div className="sidebar-bottom">
        <SidebarItem
          icon="⚙️"
          label="Settings"
          active={activeItem === "Settings"}
          onClick={() => setActiveItem("Settings")}
        />

        <div className="sidebar-profile">
          <div className="profile-avatar">D</div>
          <div className="profile-info">
            <strong>Diyorbek</strong>
            <span>Personal Account</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
