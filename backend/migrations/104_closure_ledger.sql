CREATE TABLE exterior_window_ledger (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    work_id bigint NOT NULL REFERENCES facade_work_requests,
    assessment_id bigint,
    action text NOT NULL CHECK (action IN ('deferred','released','suspended','completed')),
    reason text NOT NULL,
    record_ref text NOT NULL,
    recorded_by bigint NOT NULL REFERENCES app_users,
    policy_snapshot jsonb NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (work_id, assessment_id) REFERENCES occupancy_assessments (work_id, id),
    CHECK ((action IN ('deferred','released')) = (assessment_id IS NOT NULL))
);
CREATE INDEX exterior_window_history ON exterior_window_ledger (work_id, id);
