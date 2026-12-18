import { desc, eq } from 'drizzle-orm';
import { redirect } from 'next/navigation';
import { headers } from 'next/headers';
import { db } from '@/db';
import { tasks } from '@/db/schema';
import { auth } from '@/lib/auth';
import { requireUser } from '@/lib/session';
import { TaskForm } from '@/components/task-form';
import { toggleTask, deleteTask } from './actions';

export default async function TasksPage() {
  const user = await requireUser();

  const myTasks = await db
    .select()
    .from(tasks)
    .where(eq(tasks.userId, user.id))
    .orderBy(desc(tasks.createdAt));

  async function handleSignOut() {
    'use server';
    await auth.api.signOut({ headers: await headers() });
    redirect('/sign-in');
  }

  return (
    <main className="mx-auto max-w-xl p-6">
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">รายการงานของฉัน</h1>
          <p className="text-sm text-neutral-500">{user.email}</p>
        </div>
        <form action={handleSignOut}>
          <button
            type="submit"
            className="min-h-10 rounded-md border px-3 text-sm"
          >
            ออกจากระบบ
          </button>
        </form>
      </header>

      <TaskForm />

      <ul className="space-y-2">
        {myTasks.map((task) => (
          <li
            key={task.id}
            className="flex items-center justify-between gap-3 rounded-md border p-3"
          >
            <form action={toggleTask.bind(null, task.id, task.completed)}>
              <button
                type="submit"
                className={`text-left ${task.completed ? 'line-through text-neutral-400' : ''}`}
              >
                {task.completed ? '☑ ' : '☐ '}
                {task.title}
              </button>
            </form>

            <form action={deleteTask.bind(null, task.id)}>
              <button
                type="submit"
                className="min-h-9 rounded px-2 text-sm text-red-600 hover:bg-red-50"
              >
                ลบ
              </button>
            </form>
          </li>
        ))}
        {myTasks.length === 0 && (
          <li className="py-8 text-center text-sm text-neutral-500">
            ยังไม่มีรายการงาน ลองเพิ่มงานแรกด้านบน
          </li>
        )}
      </ul>
    </main>
  );
}
