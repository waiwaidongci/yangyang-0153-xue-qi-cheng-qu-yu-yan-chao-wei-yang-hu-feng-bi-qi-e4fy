CREATE TABLE facade_work_requests (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    zone_id bigint NOT NULL REFERENCES facade_zones,
    reference text NOT NULL UNIQUE,
    activity text NOT NULL CHECK (activity IN ('quiet_visual','access_platform','surface_repair')),
    start_on date NOT NULL,
    end_on date NOT NULL,
    plan_ref text NOT NULL,
    requested_by bigint NOT NULL REFERENCES app_users,
    state text NOT NULL DEFAULT 'planned' CHECK (state IN ('planned','deferred','released','completed')),
    CHECK (start_on <= end_on)
);
CREATE INDEX facade_work_released ON facade_work_requests (zone_id, start_on, end_on) WHERE state = 'released';
CREATE TABLE occupancy_assessments (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    work_id bigint NOT NULL REFERENCES facade_work_requests,
    job_id uuid NOT NULL UNIQUE REFERENCES worker_jobs,
    snapshot_sha text NOT NULL CHECK (length(snapshot_sha)=64),
    output jsonb,
    calculated_at timestamptz,
    UNIQUE (work_id, id),
    CHECK ((output IS NULL) = (calculated_at IS NULL))
);
