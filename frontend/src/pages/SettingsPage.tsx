import { useState } from 'react';

export default function SettingsPage() {
  const [darkMode, setDarkMode] = useState(false);
  const [notifications, setNotifications] = useState(true);

  return (
    <div>
      <h1 style={styles.heading}>⚙️ Settings</h1>

      <div style={styles.card}>
        <h3 style={styles.sectionTitle}>Appearance</h3>
        <label style={styles.toggleRow}>
          <span>🌙 Dark Mode</span>
          <input
            type="checkbox"
            checked={darkMode}
            onChange={(e) => setDarkMode(e.target.checked)}
            style={{ width: '18px', height: '18px' }}
          />
        </label>
      </div>

      <div style={styles.card}>
        <h3 style={styles.sectionTitle}>Notifications</h3>
        <label style={styles.toggleRow}>
          <span>🔔 Email Notifications</span>
          <input
            type="checkbox"
            checked={notifications}
            onChange={(e) => setNotifications(e.target.checked)}
            style={{ width: '18px', height: '18px' }}
          />
        </label>
      </div>

      <div style={styles.card}>
        <h3 style={styles.sectionTitle}>Account</h3>
        <button style={styles.dangerBtn}>⚠️ Delete My Account</button>
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  heading: { fontSize: '1.75rem', marginBottom: '1.5rem' },
  card: {
    background: 'white',
    padding: '1.5rem',
    borderRadius: '12px',
    marginBottom: '1rem',
    boxShadow: '0 1px 3px rgba(0,0,0,0.05)',
  },
  sectionTitle: { fontSize: '1rem', color: '#0f172a', marginBottom: '1rem' },
  toggleRow: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '0.5rem 0',
    cursor: 'pointer',
  },
  dangerBtn: {
    padding: '0.625rem 1rem',
    borderRadius: '6px',
    border: 'none',
    background: '#fee2e2',
    color: '#dc2626',
  },
};
