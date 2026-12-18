'use server';

import { z } from 'zod';
import { and, eq } from 'drizzle-orm';
import { revalidatePath } from 'next/cache';
import { db } from '@/db';
import { tasks } from '@/db/schema';
import { requireUser } from '@/lib/session';

const createTaskSchema = z.object({
  title: z.string().trim().min(1, 'กรุณ[span_60](start_span)[span_60](end_span)ากรอกชื่องาน').max(120, 'ยาวไม่เกิน 120 ตัวอักษร'),
});

export type FormState = {
  error?: string;
  success?: boolean;
};

export async function createTask(
  _prevState: FormState,
  formData: FormData
): Promise<FormState> {
  const user = await requireUser();

  const parsed = createTaskSchema.safeParse({
    title: formData.get('title'),
  });

  if (!parsed.success) {
    const flattened = z.flattenError(parsed.error);
    return { error: flattened.fieldErrors.title?.[0] ?? 'ข้อมูลไม่ถูกต้อง' };
  }

  try {
    await db.insert(tasks).values({
      userId: user.id,
      title: parsed.data.title,
    });
  } catch (err) {
    console.error('Insert task failed:', err);
    return { error: 'ไม่สามารถบันทึกข้อมูลได้ กรุณาลองใหม่' };
  }

  revalidatePath('/tasks');
  return { success: true };
}

export async function toggleTask(id: number, currentCompleted: boolean) {
  const user = await requireUser();

  // ใช้ and(eq(id), eq(userId)) เพื่อป้องกันผู้ใช้แก้ข้อมูลของคนอื่น
  await db
    .update(tasks)
    .set({ completed: !currentCompleted })
    .where(and(eq(tasks.id, id), eq(tasks.userId, user.id)));

  revalidatePath('/tasks');
}

export async function deleteTask(id: number) {
  const user = await requireUser();

  await db
    .delete(tasks)
    .where(and(eq(tasks.id, id), eq(tasks.userId, user.id)));

  revalidatePath('/tasks');
}
