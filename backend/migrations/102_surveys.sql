CREATE TABLE historic_detection_visits (
    exposure text NOT NULL CHECK (exposure IN ('sheltered','open')),
    history_site text NOT NULL,
    repeat_no smallint NOT NULL CHECK (repeat_no BETWEEN 1 AND 12),
    detected boolean NOT NULL,
    PRIMARY KEY (exposure, history_site, repeat_no)
);
CREATE TABLE exterior_visits (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    zone_id bigint NOT NULL REFERENCES facade_zones,
    visit_on date NOT NULL,
    observation text NOT NULL CHECK (observation IN ('detected','clear','obscured')),
    minutes integer NOT NULL CHECK (minutes BETWEEN 5 AND 90),
    observer_code text NOT NULL,
    evidence_ref text NOT NULL UNIQUE,
    entered_by bigint NOT NULL REFERENCES app_users,
    entered_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (zone_id, visit_on, observer_code),
    CHECK (observation = 'obscured' OR minutes >= 15)
);
CREATE INDEX exterior_visits_zone_day ON exterior_visits (zone_id, visit_on DESC);
