-- Enable Row-Level Security on tenant-scoped tables
ALTER TABLE agent_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE outbox_entries ENABLE ROW LEVEL SECURITY;

-- Enforce RLS even for the table owner unless using a privileged maintenance/migration role
ALTER TABLE agent_tasks FORCE ROW LEVEL SECURITY;
ALTER TABLE outbox_entries FORCE ROW LEVEL SECURITY;

-- Helper expression: returns current tenant ID or NULL if unset (fails closed)
-- Using current_setting('app.current_tenant_id', true) avoids errors when unset.

-- Policy for agent_tasks: isolate SELECT, INSERT, UPDATE, DELETE by tenant_id
DROP POLICY IF EXISTS agent_tasks_tenant_isolation ON agent_tasks;
CREATE POLICY agent_tasks_tenant_isolation ON agent_tasks
    USING (
        tenant_id = current_setting('app.current_tenant_id', true)
        AND NULLIF(current_setting('app.current_tenant_id', true), '') IS NOT NULL
    )
    WITH CHECK (
        tenant_id = current_setting('app.current_tenant_id', true)
        AND NULLIF(current_setting('app.current_tenant_id', true), '') IS NOT NULL
    );

-- Policy for outbox_entries: isolate SELECT, INSERT, UPDATE, DELETE by tenant_id
DROP POLICY IF EXISTS outbox_entries_tenant_isolation ON outbox_entries;
CREATE POLICY outbox_entries_tenant_isolation ON outbox_entries
    USING (
        tenant_id = current_setting('app.current_tenant_id', true)
        AND NULLIF(current_setting('app.current_tenant_id', true), '') IS NOT NULL
    )
    WITH CHECK (
        tenant_id = current_setting('app.current_tenant_id', true)
        AND NULLIF(current_setting('app.current_tenant_id', true), '') IS NOT NULL
    );
