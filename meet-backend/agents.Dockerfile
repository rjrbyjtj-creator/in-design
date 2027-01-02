FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
ARG AGORA_COMMIT=d731f3063db98be8fbd747c59739b9bdef977b7c
RUN apt-get update && apt-get install -y --no-install-recommends git ffmpeg libgomp1 build-essential && rm -rf /var/lib/apt/lists/*
RUN git init /opt/agora && cd /opt/agora && git remote add origin https://github.com/0xyg3n/Agora.git && git fetch --depth 1 origin ${AGORA_COMMIT} && git checkout FETCH_HEAD
WORKDIR /opt/agora/agent
RUN pip install --no-cache-dir -r requirements.txt
ENV AGORA_CACHE_DIR=/tmp/agora/cache
CMD ["python", "agent.py", "start"]
