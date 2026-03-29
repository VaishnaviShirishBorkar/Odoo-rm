import { NavLink, Outlet } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import {
<<<<<<< HEAD
  HiOutlineViewGrid, HiOutlineDocumentAdd, HiOutlineClipboardCheck,
  HiOutlineUsers, HiOutlineCog, HiOutlineLogout,
  HiOutlineDocumentReport, HiOutlineClipboardList,
  HiOutlineDesktopComputer, HiOutlineChartBar, HiOutlineCurrencyRupee
=======
  HiOutlineViewGrid,
  HiOutlineDocumentAdd,
  HiOutlineClipboardCheck,
  HiOutlineUsers,
  HiOutlineCog,
  HiOutlineLogout,
>>>>>>> 92f327561f3d5898a40c4fa277f5c9a426db665b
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
    { section: 'Overview' },
    { to: '/admin/dashboard', label: 'Dashboard', icon: <HiOutlineChartBar /> },
    { section: 'Management' },
    { to: '/admin/expenses', label: 'Expense Oversight', icon: <HiOutlineDocumentReport /> },
    { to: '/admin/users', label: 'User Management', icon: <HiOutlineUsers /> },
    { to: '/admin/rules', label: 'Approval Rules', icon: <HiOutlineCog /> },
    { section: 'Compliance' },
    { to: '/admin/audit', label: 'Audit Trail', icon: <HiOutlineClipboardList /> },
    { section: 'System' },
    { to: '/admin/system', label: 'System Monitor', icon: <HiOutlineDesktopComputer /> },
  ],
};

const ROLE_BADGE = {
  admin:    { bg: 'rgba(113,75,103,0.18)', color: '#8d6584', label: 'Admin' },
  manager:  { bg: 'rgba(1,126,132,0.15)',  color: '#02999f', label: 'Manager' },
  employee: { bg: 'rgba(33,183,153,0.12)', color: '#21B799', label: 'Employee' },
};

export default function MainLayout() {
  const { user, logout } = useAuth();
  const links = navByRole[user?.role] || navByRole.employee;
  const badge = ROLE_BADGE[user?.role] || ROLE_BADGE.employee;

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-logo">
<<<<<<< HEAD
          <div className="sidebar-logo-icon"><HiOutlineCurrencyRupee /></div>
=======
          <div className="sidebar-logo-icon">RZ</div>
>>>>>>> 92f327561f3d5898a40c4fa277f5c9a426db665b
          <div>
            <h1>Reimburze</h1>
            <span>{user?.company_name}</span>
          </div>
        </div>

        <nav className="sidebar-nav">
          {links.map((link, idx) => {
            if (link.section) {
              return (
                <div key={`sec-${idx}`} style={{
                  fontSize: '0.62rem',
                  fontWeight: 700,
                  textTransform: 'uppercase',
                  letterSpacing: '0.1em',
                  color: 'var(--text-muted)',
                  padding: '10px 14px 4px',
                  marginTop: idx === 0 ? 0 : 6,
                }}>
                  {link.section}
                </div>
              );
            }
            return (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
              >
                <span className="icon">{link.icon}</span>
                {link.label}
              </NavLink>
            );
          })}
        </nav>

        <div className="sidebar-user">
          <div className="sidebar-user-info">
            <div className="sidebar-avatar">{user?.name?.charAt(0)?.toUpperCase()}</div>
            <div>
              <div className="sidebar-user-name">{user?.name}</div>
              <div style={{
                display: 'inline-block',
                fontSize: '0.62rem',
                fontWeight: 700,
                textTransform: 'uppercase',
                letterSpacing: '0.06em',
                background: badge.bg,
                color: badge.color,
                padding: '1px 7px',
                borderRadius: 100,
                marginTop: 3,
              }}>
                {badge.label}
              </div>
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
