// src/app/tasks/page.tsx (Server Component)
import { eq, desc } from 'drizzle-orm';
import { db } from '@/db';
import { tasks } from '@/db/schema';
import { getCurrentUser } from '@/lib/auth';
import { createTask } from './actions';

export default async function TasksPage() {
  const user = await getCurrentUser();
  if (!user) {
    return <p className="p-6 text-sm">กรุณาเข้าสู่ระบบเพื่อดูรายการงานของคุณ</p>;
  }

  const myTasks = await db
    .select()
    .from(tasks)
    .where(eq(tasks.userId, user.id))
    .orderBy(desc(tasks.createdAt));

  return (
    <main className="mx-auto max-w-xl p-6">
      <h1 className="mb-[span_26](start_span)[span_26](end_span)[span_30](start_span)[span_30](end_span)4 text-2xl font-semibold">รายการงาน</h1>

      <form action={createTask} className="mb-6 flex gap-2">
        <input
          name="title"
          type="text"
          required
          maxLength={120}
          placeholder="เพิ่มงานใหม่..."
          className="min-h-10 flex-1 rounded-md border px-3"
        />
        <button
          type="submit"
          className="min-h-10 rounded-md bg-black px-4 text-white"
        >
          บันทึก
        </button>
      </form>

      <ul className="space-y-2">
        {myTasks.map((task) => (
          <li key={task.id} className="rounded-md border p-3">
            {task.title}
          </li>
        ))}
      </ul>
    </main>
  );
}
