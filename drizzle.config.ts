import 'dotenv/config';
import { defineCo[span_45](start_span)[span_45](end_span)[span_49](start_span)[span_49](end_span)nfig } from 'drizzle-kit';

export default defineConfig({
  out: './drizzle',
  schema: './src/db/schema.ts',
  dialect: 'sqlite',
  dbCredentials: {
    url: process.env.DB_FILE_NAME!,
  },
});
