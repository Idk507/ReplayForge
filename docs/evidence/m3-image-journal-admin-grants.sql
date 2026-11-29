-- Administrator-reviewed role/grant template for a dedicated image journal
-- writer. Replace every placeholder with one verified role name. The optional
-- role creation block is idempotent and creates no password; inject its login
-- credential only through the approved secret mechanism. Do not use rf_collect,
-- rf_api, or the migration owner.
--
-- Preflight: confirm the role has no inherited memberships or unrelated grants,
-- and confirm both tables are the expected migration-owned journal tables.
-- Postflight: connect as the writer and verify effective table/column grants,
-- then run only read-only history reconciliation before any authorized POST.

DO $provision$
BEGIN
    IF position('<' IN '<JOURNAL_WRITER_ROLE>') > 0 THEN
        RAISE EXCEPTION 'REPLACE_JOURNAL_WRITER_ROLE_PLACEHOLDER';
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = '<JOURNAL_WRITER_ROLE>'
    ) THEN
        EXECUTE format(
            'CREATE ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT',
            '<JOURNAL_WRITER_ROLE>'
        );
    END IF;
END
$provision$;

GRANT USAGE ON SCHEMA public TO <JOURNAL_WRITER_ROLE>;

GRANT CONNECT ON DATABASE rf_auth_local_d448de3d7a19
TO <JOURNAL_WRITER_ROLE>;

GRANT SELECT, INSERT
ON TABLE public.image_import_attempts
TO <JOURNAL_WRITER_ROLE>;

GRANT UPDATE (
    state,
    operation_id,
    result_status,
    result_image_uuid,
    updated_at
)
ON TABLE public.image_import_attempts
TO <JOURNAL_WRITER_ROLE>;

GRANT SELECT, INSERT
ON TABLE public.image_import_events
TO <JOURNAL_WRITER_ROLE>;

-- No DELETE, TRUNCATE, broad table UPDATE, schema CREATE, or membership grants.
-- Rollback, after stopping the image importer:
-- REVOKE UPDATE (state, operation_id, result_status, result_image_uuid, updated_at)
--   ON TABLE public.image_import_attempts FROM <JOURNAL_WRITER_ROLE>;
-- REVOKE SELECT, INSERT ON TABLE public.image_import_attempts
--   FROM <JOURNAL_WRITER_ROLE>;
-- REVOKE SELECT, INSERT ON TABLE public.image_import_events
--   FROM <JOURNAL_WRITER_ROLE>;
-- REVOKE USAGE ON SCHEMA public FROM <JOURNAL_WRITER_ROLE>;
-- REVOKE CONNECT ON DATABASE rf_auth_local_d448de3d7a19
--   FROM <JOURNAL_WRITER_ROLE>;
