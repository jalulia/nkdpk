import { createHubHandler } from './model.mjs';

// Authentication is performed inside the handler. No service credential reaches clients.
Deno.serve(createHubHandler({
  base: Deno.env.get('SUPABASE_URL')!,
  service: Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!,
}));
