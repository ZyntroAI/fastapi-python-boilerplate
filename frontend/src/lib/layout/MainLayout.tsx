import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button } from '@/components/ui/button';
import { Sheet, SheetContent, SheetTrigger } from '@/components/ui/sheet';
import { Menu } from 'lucide-react';

interface Props {
  children: ReactNode;
}

export default function MainLayout({ children }: Props) {
  const { user, logout } = useAuth();
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '📊' },
    { path: '/dashboard/items', label: 'Items', icon: '📦' },
    { path: '/dashboard/settings', label: 'Settings', icon: '⚙️' },
  ];
  const SidebarContent = () => (
     <div className="flex flex-col h-full">
       <div className="text-xl font-bold text-white mb-8">⚡ ZyntroAI</div>
       <nav className="flex flex-col gap-2">
         {navItems.map(item => (
           <Link
             key={item.path}
             to={item.path}
             onClick={() => setMobileOpen(false)}
             className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
               location.pathname === item.path
                 ? 'bg-slate-800 text-white'
                 : 'text-slate-300 hover:bg-slate-800'
             }`}
           >
             <span>{item.icon}</span>
             <span>{item.label}</span>
           </Link>
         ))}
       </nav>
       <div className="mt-auto pt-6 border-t border-slate-800">
         <div className="text-white mb-4">
           <strong>{user?.email?.split('@')[0]}</strong>
           <p className="text-xs text-slate-400">{user?.email}</p>
         </div>
         <Button variant="destructive" onClick={logout} className="w-full">
           🚪 Logout
         </Button>
       </div>
     </div>
   );
  return (
    <div className="flex min-h-screen bg-slate-100">
       {/* Desktop Sidebar */}
       <aside className="hidden lg:block w-64 bg-slate-900 p-6">
         <SidebarContent />
       </aside>
       {/* Mobile Sidebar Trigger */}
       <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
         <SheetTrigger asChild>
           <Button variant="ghost" className="lg:hidden fixed top-4 left-4 z-50">
             <Menu />
           </Button>
         </SheetTrigger>
         <SheetContent side="left" className="bg-slate-900 border-0 w-64 p-6">
           <SidebarContent />
         </SheetContent>
       </Sheet>
               

      {/* Main Content */}
      <main className="flex-1 p-6 lg:p-8 pt-16 lg:pt-8 overflow-y-auto">
        {children}
        </main>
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
