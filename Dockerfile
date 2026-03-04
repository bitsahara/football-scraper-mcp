# Football Scraper MCP Server Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copy the project files into the container
COPY . .

# Upgrade pip and install dependencies
RUN pip install --upgrade pip \
    && pip install --no-cache-dir .

# The MCP server runs over stdio, so no port is explicitly exposed.

# Run the MCP server
CMD ["python3", "src/server.py"]
