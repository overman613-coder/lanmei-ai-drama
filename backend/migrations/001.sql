-- Dedicated Supabase project; run before deployment. Server-only tables.
CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,title TEXT NOT NULL,status TEXT NOT NULL,outline TEXT,episodes TEXT NOT NULL,report TEXT,error TEXT,created DOUBLE PRECISION NOT NULL);
CREATE TABLE IF NOT EXISTS market(id TEXT PRIMARY KEY,data TEXT NOT NULL,observed DOUBLE PRECISION NOT NULL);
CREATE TABLE IF NOT EXISTS logs(id TEXT PRIMARY KEY,job TEXT,agent TEXT,detail TEXT,created DOUBLE PRECISION);
CREATE TABLE IF NOT EXISTS attempts(id TEXT PRIMARY KEY,job TEXT,episode INTEGER,draft TEXT,review TEXT,created DOUBLE PRECISION);
CREATE TABLE IF NOT EXISTS job_skills(job TEXT PRIMARY KEY,hash TEXT NOT NULL,rules TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS team_members(user_id TEXT PRIMARY KEY,role TEXT NOT NULL CHECK(role IN ('admin','editor','viewer')));
CREATE TABLE IF NOT EXISTS queue(job TEXT PRIMARY KEY,created DOUBLE PRECISION NOT NULL);
CREATE INDEX IF NOT EXISTS queue_created ON queue(created);
CREATE INDEX IF NOT EXISTS logs_job ON logs(job);
CREATE INDEX IF NOT EXISTS attempts_job ON attempts(job,episode);
DO $$ DECLARE t text; BEGIN FOREACH t IN ARRAY ARRAY['jobs','market','logs','attempts','job_skills','team_members','queue'] LOOP EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY',t); EXECUTE format('REVOKE ALL ON public.%I FROM anon, authenticated',t); END LOOP; END $$;
-- After creating invited users in Authentication, insert their UUIDs:
-- INSERT INTO team_members VALUES ('actual-auth-user-uuid','admin');
