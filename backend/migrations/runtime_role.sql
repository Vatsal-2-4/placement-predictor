-- Run as the migration owner after applying migrations. Grant this role to
-- the dedicated backend LOGIN role. Never grant it to browser-facing roles.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'placify_api') THEN
        CREATE ROLE placify_api NOLOGIN;
    END IF;
END
$$;

GRANT USAGE ON SCHEMA public TO placify_api;
GRANT SELECT, INSERT ON users, assessment_attempts, assessment_receipts TO placify_api;
GRANT SELECT, INSERT, UPDATE ON student_profiles, plan_actions TO placify_api;
GRANT USAGE ON SEQUENCE users_id_seq, assessment_attempts_id_seq, plan_actions_id_seq TO placify_api;

DO $$
DECLARE
    app_table text;
BEGIN
    FOREACH app_table IN ARRAY ARRAY['users', 'student_profiles', 'assessment_attempts', 'assessment_receipts', 'plan_actions']
    LOOP
        EXECUTE format('DROP POLICY IF EXISTS placify_api_access ON public.%I', app_table);
        EXECUTE format('CREATE POLICY placify_api_access ON public.%I TO placify_api USING (true) WITH CHECK (true)', app_table);
    END LOOP;
END
$$;
