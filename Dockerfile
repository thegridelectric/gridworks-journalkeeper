# syntax=docker/dockerfile:1
#
# The journal keeper as one image. CI publishes it as
# ghcr.io/thegridelectric/gjk:<YYYYMMDD>__<short sha> (image.yml); a local
# build takes the same tag with a __dirty suffix (README "The image").
#
# The image holds the gjk package with its locked dependencies and runs
# run_journal_keeper.py, the entry the systemd unit runs: one consumer
# that writes the broker's traffic to the journal database. Every setting
# is a GJK_ environment variable (template.env lists them); no .env is
# baked in. The keeper's state is its database, so the image has no
# volume.

FROM python:3.12-slim-bookworm AS build
COPY --from=ghcr.io/astral-sh/uv:0.12.23 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src/ src/
RUN uv sync --locked --no-dev --no-editable && rm -rf /root/.cache/uv

FROM python:3.12-slim-bookworm
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY run_journal_keeper.py ./
RUN groupadd --gid 1000 gjk \
    && useradd --uid 1000 --gid 1000 --create-home gjk
USER gjk
ENV PATH="/app/.venv/bin:$PATH"
CMD ["python", "run_journal_keeper.py"]
