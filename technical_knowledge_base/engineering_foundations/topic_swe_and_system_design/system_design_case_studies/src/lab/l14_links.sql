CREATE TABLE links (
  code   text   PRIMARY KEY,
  url    text   NOT NULL,
  clicks bigint NOT NULL DEFAULT 0
);
