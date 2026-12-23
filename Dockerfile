FROM python:3.15-slim

WORKDIR /app

RUN apt-get update

RUN apt-get install -y libpq-dev postgresql-client python3-dev \
    gdal-bin libgdal-dev python3-gdal\
    make build-essential libssl-dev zlib1g-dev \
    libbz2-dev libreadline-dev libsqlite3-dev \
    llvm libncurses5-dev libncursesw5-dev xz-utils \
    tk-dev libffi-dev liblzma-dev \
     --no-install-recommends && \
    apt-get clean -y

# Set GDAL/GEOS library paths
ENV GDAL_LIBRARY_PATH=/lib/x86_64-linux-gnu/libgdal.so.36
ENV GEOS_LIBRARY_PATH=/lib/x86_64-linux-gnu/libgeos_c.so.1
ENV LD_LIBRARY_PATH=/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH

# The virtualenv lives outside /app so docker-compose's source mount does not hide it
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/
ENV UV_PROJECT_ENVIRONMENT=/opt/venv UV_PYTHON_DOWNLOADS=never
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml uv.lock /app/
RUN uv sync --locked

ENTRYPOINT ["bash"]