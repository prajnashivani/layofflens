-- One Postgres server, separate database per service (no cross-DB access).
CREATE DATABASE gateway;
CREATE DATABASE correlation;
CREATE DATABASE scraper;
CREATE DATABASE normalization;
CREATE DATABASE alerting;

GRANT ALL PRIVILEGES ON DATABASE gateway TO layofflens;
GRANT ALL PRIVILEGES ON DATABASE correlation TO layofflens;
GRANT ALL PRIVILEGES ON DATABASE scraper TO layofflens;
GRANT ALL PRIVILEGES ON DATABASE normalization TO layofflens;
GRANT ALL PRIVILEGES ON DATABASE alerting TO layofflens;
