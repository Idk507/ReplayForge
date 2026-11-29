-- Operator-reviewed least-privilege grants for the M3 verification worker.
-- Run only after the separately authorized 0031 -> 0035 migration and only
-- while connected as a database administrator to the exact target database.
-- This file creates no role and contains no password.
--
-- One-time role provisioning (admin, scoped authorization required):
--   CREATE ROLE rf_verification_worker_d448de3d7a19
--     WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
--     NOINHERIT NOREPLICATION;
-- Then use psql's interactive `\password rf_verification_worker_d448de3d7a19`
-- prompt; never put its password in this file or command history.

BEGIN;

DO $$
DECLARE
    expected_role CONSTANT text := 'rf_verification_worker_d448de3d7a19';
    role_row record;
    required_table text;
BEGIN
    IF current_database() <> 'rf_auth_local_d448de3d7a19' THEN
        RAISE EXCEPTION 'WRONG_DATABASE';
    END IF;

    SELECT rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolinherit,
           rolreplication
      INTO role_row
      FROM pg_roles
     WHERE rolname = expected_role;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'WORKER_ROLE_MISSING_OR_PRIVILEGED';
    END IF;
    IF NOT role_row.rolcanlogin OR role_row.rolsuper OR role_row.rolcreatedb
       OR role_row.rolcreaterole
       OR role_row.rolinherit OR role_row.rolreplication THEN
        RAISE EXCEPTION 'WORKER_ROLE_MISSING_OR_PRIVILEGED';
    END IF;

    IF EXISTS (
        SELECT 1 FROM pg_auth_members m
        JOIN pg_roles parent ON parent.oid = m.roleid
        JOIN pg_roles member ON member.oid = m.member
        WHERE parent.rolname = expected_role OR member.rolname = expected_role
    ) THEN
        RAISE EXCEPTION 'WORKER_ROLE_MEMBERSHIP_DENIED';
    END IF;

    FOREACH required_table IN ARRAY ARRAY[
        'alembic_version', 'runs', 'job_leases', 'repository_grants',
        'replay_reservations', 'baseline_actions', 'baseline_receipts',
        'baseline_submissions', 'baseline_preparations',
        'baseline_dispatch_intents', 'baseline_operation_records',
        'materialization_intents', 'materialization_operations',
        'materialization_results', 'replay_submissions',
        'replay_submission_results', 'replay_preparations',
        'replay_produced_receipts', 'patched_materialization_intents',
        'patched_materialization_operations', 'patched_materialization_results',
        'evidence_bundles', 'verification_results', 'run_events'
    ] LOOP
        IF to_regclass('public.' || required_table) IS NULL THEN
            RAISE EXCEPTION 'REQUIRED_WORKER_TABLE_MISSING: %', required_table;
        END IF;
    END LOOP;
END $$;

GRANT CONNECT ON DATABASE rf_auth_local_d448de3d7a19
    TO rf_verification_worker_d448de3d7a19;
GRANT USAGE ON SCHEMA public TO rf_verification_worker_d448de3d7a19;

GRANT SELECT ON TABLE
    public.alembic_version,
    public.runs,
    public.job_leases,
    public.repository_grants,
    public.replay_reservations,
    public.baseline_actions,
    public.baseline_receipts,
    public.baseline_submissions,
    public.baseline_preparations,
    public.baseline_dispatch_intents,
    public.baseline_operation_records,
    public.materialization_intents,
    public.materialization_operations,
    public.materialization_results,
    public.replay_submissions,
    public.replay_submission_results,
    public.replay_preparations,
    public.replay_produced_receipts,
    public.patched_materialization_intents,
    public.patched_materialization_operations,
    public.patched_materialization_results,
    public.evidence_bundles,
    public.verification_results,
    public.run_events
    TO rf_verification_worker_d448de3d7a19;

GRANT INSERT ON TABLE
    public.verification_results,
    public.run_events
    TO rf_verification_worker_d448de3d7a19;

-- PostgreSQL row locks require UPDATE privilege. Column grants retain the
-- intended writes while preventing unrelated checkpoint/lease field changes.
GRANT UPDATE (checkpoint, version) ON TABLE public.runs
    TO rf_verification_worker_d448de3d7a19;
GRANT UPDATE (status, worker_id, token, leased_until, attempt_count)
    ON TABLE public.job_leases
    TO rf_verification_worker_d448de3d7a19;

DO $$
DECLARE
    worker CONSTANT text := 'rf_verification_worker_d448de3d7a19';
BEGIN
    IF NOT has_column_privilege(worker, 'public.runs', 'checkpoint', 'UPDATE')
       OR NOT has_column_privilege(worker, 'public.runs', 'version', 'UPDATE')
       OR NOT has_column_privilege(worker, 'public.job_leases', 'status', 'UPDATE')
       OR NOT has_column_privilege(worker, 'public.job_leases', 'worker_id', 'UPDATE')
       OR NOT has_column_privilege(worker, 'public.job_leases', 'token', 'UPDATE')
       OR NOT has_column_privilege(worker, 'public.job_leases', 'leased_until', 'UPDATE')
       OR NOT has_column_privilege(worker, 'public.job_leases', 'attempt_count', 'UPDATE')
       OR has_table_privilege(worker, 'public.runs', 'UPDATE')
       OR has_table_privilege(worker, 'public.job_leases', 'UPDATE')
       OR has_schema_privilege(worker, 'public', 'CREATE')
       OR has_table_privilege(worker, 'public.auth_credentials', 'SELECT') THEN
        RAISE EXCEPTION 'WORKER_PRIVILEGE_ASSERTION_FAILED';
    END IF;
END $$;

COMMIT;
