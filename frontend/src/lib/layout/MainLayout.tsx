import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

interface Props {
  children: ReactNode;
}

export default function MainLayout({ children }: Props) {
  const { user, logout } = useAuth();
  const location = useLocation();

  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '📊' },
    { path: '/dashboard/items', label: 'Items', icon: '📦' },
    { path: '/dashboard/settings', label: 'Settings', icon: '⚙️' },
  ];

  return (
    <div style={styles.wrapper}>
      {/* Sidebar */}
      <aside style={styles.sidebar}>
        <div style={styles.logo}>⚡ ZyntroAI</div>
        <nav style={styles.nav}>
          {navItems.map(item => (
            <Link
              key={item.path}
              to={item.path}
              style={{
                ...styles.navLink,
                ...(location.pathname === item.path ? styles.navLinkActive : {}),
              }}
            >
              <span>{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>
        <div style={styles.sidebarFooter}>
          <div style={styles.userInfo}>
            <strong>{user?.email?.split('@')[0]}</strong>
            <small>{user?.email}</small>
          </div>
          <button onClick={logout} style={styles.logoutBtn}>🚪 Logout</button>
        </div>
      </aside>

      {/* Main Content */}
      <main style={styles.content}>{children}</main>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  wrapper: { display: 'flex', minHeight: '100vh', background: '#f1f5f9' },
  sidebar: {
    width: '260px',
    background: '#0f172a',
    color: 'white',
    display: 'flex',
    flexDirection: 'column',
    padding: '1.5rem',
  },
  logo: { fontSize: '1.25rem', fontWeight: 700, marginBottom: '2rem' },
  nav: { display: 'flex', flexDirection: 'column', gap: '0.5rem' },
  navLink: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.75rem',
    padding: '0.75rem 1rem',
    borderRadius: '8px',
    color: '#cbd5e1',
    textDecoration: 'none',
    transition: 'background 0.2s',
  },
  navLinkActive: { background: '#1e293b', color: 'white' },
  sidebarFooter: { marginTop: 'auto', paddingTop: '1.5rem', borderTop: '1px solid #1e293b' },
  userInfo: { marginBottom: '1rem' },
  logoutBtn: {
    width: '100%',
    padding: '0.625rem',
    borderRadius: '6px',
    border: 'none',
    background: '#dc2626',
    color: 'white',
  },
  content: { flex: 1, padding: '2rem', overflowY: 'auto' },
};
