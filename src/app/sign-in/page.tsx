'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { authClient } from '@/lib/auth-client';

export default function SignInPage() {
  const router = useRouter();
  const [isRegister, setIsRegister] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError('');
    setLoading(true);

    const formData = new FormData(e.currentTarget);
    const email = String(formData.get('email'));
    const password = String(formData.get('password'));
    const name = String(formData.get('name') ?? '');

    const result = isRegister
      ? await authClient.signUp.email({ email, password, name })
      : await authClient.signIn.email({ email, password });

    setLoading(false);

    if (result.error) {
      setError(result.error.message ?? 'เกิดข้อผิดพลาดในการเข้าสู่ระบบ');
      return;
    }

    router.push('/tasks');
    router.refresh();
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center p-6">
      <h1 className="mb-6 text-2xl font-semibold">
        {isRegister ? 'สร้างบัญชีใหม่' : 'เข้าสู่ระบบ'}
      </h1>

      <form onSubmit={handleSubmit} className="space-y-4">
        {isRegister && (
          <input
            name="name"
            type="text"
            required
            placeholder="ชื่อของคุณ"
            className="min-h-11 w-full rounded-md border px-3"
          />
        )}
        <input
          name="email"
          type="email"
          required
          placeholder="อีเมล"
          className="min-h-11 w-full rounded-md border px-3"
        />
        <input
          name="password"
          type="password"
          required
          minLength={8}
          placeholder="รหัสผ่าน (อย่างน้อย 8 ตัวอักษร)"
          className="min-h-11 w-full rounded-md border px-3"
        />

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={loading}
          className="min-h-11 w-full rounded-md bg-black text-white disabled:opacity-50"
        >
          {loading ? 'กำลังดำเนินการ...' : isRegister ? 'สมัครสมาชิก' : 'เข้าสู่ระบบ'}
        </button>
      </form>

      <button
        type="button"
        onClick={() => setIsRegister((prev) => !prev)}
        className="mt-4 text-sm text-neutral-600 underline"
      >
        {isRegister ? 'มีบัญชีแล้ว? เข้าสู่ระบบ' : 'ยังไม่มีบัญชี? สมัครสมาชิก'}
      </button>
    </main>
  );
}
