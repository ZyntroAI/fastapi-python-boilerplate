import { useEffect, useState } from 'react';
import api from '../lib/services/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card } from '@/components/ui/card';


interface Item {
  id: number;
  name: string;
  description?: string;
}

export default function ItemsPage() {
  const [items, setItems] = useState<Item[]>([]);
  const [loading, setLoading] = useState(true);
  const [newName, setNewName] = useState('');

  const fetchItems = async () => {
    try {
      const res = await api.get('/api/v1/items');
      setItems(res.data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchItems(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim()) return;
    try {
      await api.post('/api/v1/items', { name: newName });
      setNewName('');
      fetchItems();
    } catch (e) {
      console.error(e);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.delete(`/api/v1/items/${id}`);
      fetchItems();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div>
      <h1 style={styles.heading}>📦 Items</h1>

      <form onSubmit={handleAdd} style={styles.form}>
        <input
          placeholder="New item name..."
          value={newName}
          onChange={(e) => setNewName(e.target.value)}
          className="flex-1"
          style={styles.input}
        />
        <button type="submit" style={styles.btn}>➕ Add Item</button>
      </form>

      {loading ? (
        <p>Loading...</p>
      ) : (
        <div style={styles.list}>
          {items.length === 0 ? (
          <Card className="p-8 text-center text-slate-500">
            No items yet. Add one above!
         </Card>
            <p style={{ textAlign: 'center', color: '#64748b' }}>No items yet. Add one above!</p>
          ) : (
            items.map(item => (
              <div key={item.id} style={styles.itemRow}>
                <div>
                  <strong>{item.name}</strong>
                  <div className="flex flex-col gap-3">
                  {item.description && <p style={styles.desc}>{item.description}</p>}
                </div>
                <button onClick={() => handleDelete(item.id)} style={styles.delBtn}>✕</button>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  heading: { fontSize: '1.75rem', marginBottom: '1.5rem' },
  form: { display: 'flex', gap: '0.75rem', marginBottom: '2rem' },
  input: { flex: 1, padding: '0.75rem', borderRadius: '8px', border: '1px solid #cbd5e1' },
  btn: { padding: '0.75rem 1.25rem', borderRadius: '8px', border: 'none', background: '#16a34a', color: 'white' },
  list: { display: 'flex', flexDirection: 'column', gap: '0.75rem' },
  itemRow: {
    background: 'white',
    padding: '1rem 1.25rem',
    borderRadius: '8px',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    boxShadow: '0 1px 3px rgba(0,0,0,0.05)',
  },
  desc: { fontSize: '0.875rem', color: '#64748b', marginTop: '0.25rem' },
  delBtn: {
    width: '28px',
    height: '28px',
    borderRadius: '50%',
    border: 'none',
    background: '#fee2e2',
    color: '#dc2626',
  },
};
