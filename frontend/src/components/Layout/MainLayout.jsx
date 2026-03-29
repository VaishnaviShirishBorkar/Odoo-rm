import { NavLink, Outlet } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import {
  HiOutlineViewGrid,
  HiOutlineDocumentAdd,
  HiOutlineClipboardCheck,
  HiOutlineUsers,
  HiOutlineCog,
  HiOutlineLogout,
} from 'react-icons/hi';

const navByRole = {
  employee: [
    { to: '/dashboard', label: 'Dashboard', icon: <HiOutlineViewGrid /> },
    { to: '/expenses/new', label: 'New Expense', icon: <HiOutlineDocumentAdd /> },
  ],
  manager: [
    { to: '/dashboard', label: 'Dashboard', icon: <HiOutlineViewGrid /> },
    { to: '/approvals', label: 'Approvals', icon: <HiOutlineClipboardCheck /> },
    { to: '/expenses/new', label: 'New Expense', icon: <HiOutlineDocumentAdd /> },
  ],
  admin: [
    { to: '/dashboard', label: 'Dashboard', icon: <HiOutlineViewGrid /> },
    { to: '/admin/users', label: 'Users', icon: <HiOutlineUsers /> },
    { to: '/admin/rules', label: 'Approval Rules', icon: <HiOutlineCog /> },
    { to: '/approvals', label: 'Approvals', icon: <HiOutlineClipboardCheck /> },
    { to: '/expenses/new', label: 'New Expense', icon: <HiOutlineDocumentAdd /> },
  ],
};

export default function MainLayout() {
  const { user, logout } = useAuth();
  const links = navByRole[user?.role] || navByRole.employee;

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="sidebar-logo-icon">RZ</div>
          <div>
            <h1>Reimburze</h1>
            <span>{user?.company_name}</span>
          </div>
        </div>

        <nav className="sidebar-nav">
          {links.map((link) => (
            <NavLink key={link.to} to={link.to} className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
              <span className="icon">{link.icon}</span>
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-user">
          <div className="sidebar-user-info">
            <div className="sidebar-avatar">{user?.name?.charAt(0)?.toUpperCase()}</div>
            <div>
              <div className="sidebar-user-name">{user?.name}</div>
              <div className="sidebar-user-role">{user?.role}</div>
            </div>
          </div>
          <button className="sidebar-link" onClick={logout} style={{ marginTop: '4px' }}>
            <span className="icon"><HiOutlineLogout /></span>
            Sign Out
          </button>
        </div>
      </aside>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
