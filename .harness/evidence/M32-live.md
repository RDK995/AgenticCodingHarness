# M32 live run — real Docker and real Langfuse on this computer

Date: 2026-12-24

## M32-AC1 — start

### 1. Commands and output

Attempt 1:

```
$ HARNESS_TELEMETRY_WAIT=600 python3 scripts/telemetry.py start --port 3300
Docker could not start Langfuse. Run start again once Docker is working.
(exit 1)
```

Cause, from running `docker compose -p harness-telemetry --env-file .env -f docker-compose.yml up -d` directly:

```
 Image minio/minio:RELEASE.2024-10-13T13-34-11Z Error pull access denied for minio/minio, repository does not exist or may require 'docker login'
```

minio/minio is no longer served from Docker Hub (nor quay.io for any tag tried). Fix: `MINIO_IMAGE` in scripts/telemetry.py now pins
`cgr.dev/chainguard/minio@sha256:c993248207127cc1e7d551822093bfc1c23b11b23fa27dea9b97544de95571b7` (the image Langfuse's own compose uses, pinned by digest).
Regression test (failed before the fix): `StartTests.test_every_image_is_pinned_and_minio_is_not_the_removed_hub_name` in .harness-dev/test-telemetry-command.py.
No `down -v` was used; no volumes were removed.

Attempt 2 (after the fix):

```
$ HARNESS_TELEMETRY_WAIT=600 python3 scripts/telemetry.py start --port 3300
Langfuse is up.
Web address: http://127.0.0.1:3300
Login: owner@harness.local  Password: REDACTED
(exit 0)
```

### 2. docker compose ps

```
$ docker compose -p harness-telemetry -f ~/.config/harness/telemetry/langfuse/docker-compose.yml ps
NAME                                  IMAGE                                                                                              COMMAND                  SERVICE           CREATED          STATUS          PORTS
harness-telemetry-clickhouse-1        clickhouse/clickhouse-server:24.8.4.13                                                             "/entrypoint.sh"         clickhouse        13 seconds ago   Up 12 seconds   8123/tcp, 9000/tcp, 9009/tcp
harness-telemetry-langfuse-web-1      langfuse/langfuse:3.29.0                                                                           "dumb-init -- ./web/…"   langfuse-web      13 seconds ago   Up 10 seconds   127.0.0.1:3300->3000/tcp
harness-telemetry-langfuse-worker-1   langfuse/langfuse-worker:3.29.0                                                                    "dumb-init -- ./work…"   langfuse-worker   13 seconds ago   Up 11 seconds   3030/tcp
harness-telemetry-minio-1             cgr.dev/chainguard/minio@sha256:c993248207127cc1e7d551822093bfc1c23b11b23fa27dea9b97544de95571b7   "sh -c 'mkdir -p /da…"   minio             13 seconds ago   Up 12 seconds   
harness-telemetry-postgres-1          postgres:16.4                                                                                      "docker-entrypoint.s…"   postgres          13 seconds ago   Up 12 seconds   5432/tcp
harness-telemetry-redis-1             redis:7.4.1                                                                                        "docker-entrypoint.s…"   redis             13 seconds ago   Up 12 seconds   6379/tcp
```

Only the web service publishes a port: `127.0.0.1:3300->3000/tcp`.

### 3. ls -l

```
$ ls -l ~/.config/harness/telemetry/ ~/.config/harness/telemetry/langfuse/
/Users/ryankenny/.config/harness/telemetry/:
total 8
-rw-------  1 ryankenny  staff  241 Dec 24 17:06 config.json
drwx------  4 ryankenny  staff  128 Dec 24 17:05 langfuse

/Users/ryankenny/.config/harness/telemetry/langfuse/:
total 8
-rw-------  1 ryankenny  staff  3162 Dec 24 17:05 docker-compose.yml

$ ls -la ~/.config/harness/telemetry/langfuse/   (the env file is hidden from plain ls)
total 16
drwx------  4 ryankenny  staff   128 Dec 24 17:05 .
drwx------  4 ryankenny  staff   128 Dec 24 17:06 ..
-rw-------  1 ryankenny  staff   665 Dec 24 17:05 .env
-rw-------  1 ryankenny  staff  3162 Dec 24 17:05 docker-compose.yml
```

### 4. Health

```
$ curl -s http://127.0.0.1:3300/api/public/health
{"status":"OK","version":"3.29.0"}
```

### 5. Keys work (secret key redacted)

```
$ curl -s -u "pk-lf-e309f86a151f5e5666b3e9091fe44f67:sk-lf-…REDACTED" http://127.0.0.1:3300/api/public/projects
{"data":[{"id":"harness","name":"Harness"}]}
```

### 6. Loopback only

```
$ docker ps --filter name=harness-telemetry-langfuse-web --format '{{.Names}} {{.Ports}}'
harness-telemetry-langfuse-web-1 127.0.0.1:3300->3000/tcp

$ lsof -nP -iTCP:3300 -sTCP:LISTEN
COMMAND     PID      USER   FD   TYPE             DEVICE SIZE/OFF NODE NAME
OrbStack  29173 ryankenny  125u  IPv4 0xfe3f759cbf9fba3d      0t0  TCP 127.0.0.1:3300 (LISTEN)
```

Port 3300 listens only on 127.0.0.1 (OrbStack is the Docker runtime); nothing listens on a non-loopback address.
