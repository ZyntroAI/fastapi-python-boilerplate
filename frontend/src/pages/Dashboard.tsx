import { useAuth } from '../lib/context/AuthContext';
import { useNavigate } from 'react-router-dom';
export default function Dashboard() {
  const stats = [
    { label: 'Total Items', value: '128', color: 'bg-blue-50' },
    { label: 'Active Users', value: '42', color: 'bg-green-50' },
    { label: 'API Requests', value: '12.4K', color: 'bg-amber-50' },
    { label: 'System Uptime', value: '99.9%', color: 'bg-pink-50' },
  ];
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <div style={styles.layout}>
      <header style={styles.header}>
        <h1 style={styles.heading}>⚡ Dashboard</h1>
        <p className="text-slate-500 mb-8">Welcome back! Here's what's happening.</p>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
         {stats.map(item => (
           <div key={item.label} className={`${item.color} p-6 rounded-xl shadow-sm`}>
             <h3 className="text-3xl font-bold mb-1">{item.value}</h3>
             <p className="text-slate-600">{item.label}</p>
        <div style={styles.userInfo}>
          <span>Welcome, {user?.email || 'User'}</span>
          <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
        </div>
      </header>
      <main style={styles.main}>
        <div style={styles.card}>
          <h2>🎉 Welcome to your Dashboard!</h2>
          <p>Your FastAPI + React boilerplate is fully connected and authenticated.</p>
        </div>
          </div>
         ))}
      </main>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  layout: { minHeight: '100vh', background: '#f8fafc' },
  header: {
    background: 'white',
    padding: '1rem 2rem',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
  },
  heading: { fontSize: '1.25rem', color: '#1e293b' },
  userInfo: { display: 'flex', alignItems: 'center', gap: '1rem' },
  logoutBtn: {
    padding: '0.5rem 1rem',
    borderRadius: '6px',
    border: 'none',
    background: '#ef4444',
    color: 'white',
  },
  main: { padding: '2rem', maxWidth: '1200px', margin: '0 auto' },
  card: {
    background: 'white',
    padding: '2rem',
    borderRadius: '12px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
  },
};
