'use server';

import { z } from 'zod';
import { revalidatePath } from 'next/cache';
import { db } from '@/db';
import { tasks } from '@/db/schema';
import { getCurrentUser } from '@/lib/auth'; // ฟังก์ชันตรวจสอบ Session ฝั[span_124](start_span)[span_124](end_span)่ง Server

const createTaskSchema = z.object({
  title: z.string().trim().min(1, 'กรุณากรอกชื่องาน').max(120),
});

export async function createTask(formData: FormData) {
  const user = await getCurrentUser();
  if (!user) {
    throw new Error('Unauthorized');
  }

  const parsed = createTaskSchema.safeParse({
    title: formData.get('title'),
  });

  if (!parsed.success) {
    return { error: parsed.error.flatten().fieldErrors.title?.[0] ?? 'ข้อมูลไม่ถูกต้อง' };
  }

  try {
    await db.insert(tasks).values({
      userId: user.id,
      title: parsed.data.title,
    });
  } catch (err) {
    // บันทึก Error จริงลงระบบ Log ฝั่ง Server เท่านั้น ไม่ส่ง Stack Trace ออกสู่ Client
    console.error('Failed to insert task:', err);
    return { error: 'ไม่สามารถบันทึกข้อมูลได้ชั่วคราว กรุณาลองใหม่อีกครั้ง' };
  }

  revalidatePath('/tasks');
  return { ok: true };
}
