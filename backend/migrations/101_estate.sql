CREATE TABLE nest_seasons (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reference text NOT NULL UNIQUE,
    district text NOT NULL,
    opens_on date NOT NULL,
    closes_on date NOT NULL,
    buffer_days integer NOT NULL CHECK (buffer_days BETWEEN 2 AND 30),
    CHECK (opens_on < closes_on)
);
CREATE TABLE facade_zones (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    season_id bigint NOT NULL REFERENCES nest_seasons,
    zone_code text NOT NULL,
    label text NOT NULL,
    exposure text NOT NULL CHECK (exposure IN ('sheltered','open')),
    UNIQUE (season_id, zone_code),
    UNIQUE (season_id, id)
);
CREATE TABLE facade_adjacency (
    season_id bigint NOT NULL,
    zone_low bigint NOT NULL,
    zone_high bigint NOT NULL,
    PRIMARY KEY (zone_low, zone_high),
    FOREIGN KEY (season_id, zone_low) REFERENCES facade_zones (season_id, id),
    FOREIGN KEY (season_id, zone_high) REFERENCES facade_zones (season_id, id),
    CHECK (zone_low < zone_high)
);
