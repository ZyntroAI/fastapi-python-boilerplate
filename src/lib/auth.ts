import { betterAuth } from 'better-auth';
import { drizzleAdapter } from '@bett[span_36](start_span)[span_36](end_span)[span_41](start_span)[span_41](end_span)er-auth/drizzle-adapter';
import { nextCookies } from 'better-auth/next-js';
import { db } from '@/db';
import * as schema from '@/db/schema';

export const auth = betterAuth({
  database: drizzleAdapter(db, {
    provider: 'sqlite',
    schema,
  }),
  emailAndPassword: {
    enabled: true,
  },
  plugins: [nextCookies()],
});
