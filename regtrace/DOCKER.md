# Docker Setup for RegTrace

## Quick Start

### 1. Set up environment variables
Copy the example env file and add your API keys:
```bash
cp .env.example .env
```

Edit `.env` and add:
```
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

Get free API keys from:
- **Groq**: https://console.groq.com
- **Tavily**: https://app.tavily.com

### 2. Build and run with Docker Compose
```bash
docker-compose up --build
```

The API will be available at: `http://localhost:8000`

Access the health endpoint:
```bash
curl http://localhost:8000/health
```

## Usage

### Upload PDF and analyze (API)
```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@path/to/your/document.pdf" \
  -F "query=Find all compliance obligations and check coverage gaps"
```

### View Frontend
Open your browser to: `http://localhost:8000/`

## Docker Commands

### Run the container
```bash
docker-compose up
```

### Run in background
```bash
docker-compose up -d
```

### Stop the container
```bash
docker-compose down
```

### View logs
```bash
docker-compose logs -f
```

### Rebuild the image
```bash
docker-compose build --no-cache
```

### Run a one-off command in container
```bash
docker-compose exec regtrace-api python main.py
```

## Volumes

The docker-compose mounts the following volumes:
- `./data` - Input PDFs and uploaded files
- `./memory_db` - ChromaDB memory persistence
- `./chroma_db` - ChromaDB vector store persistence
- `./results` - Output compliance memos
- `./frontend` - Frontend static files

## Troubleshooting

### API key not recognized
Ensure `.env` file exists in the project root with valid API keys:
```bash
docker-compose exec regtrace-api curl http://localhost:8000/health
```

### Build fails with spacy model
The spacy model download happens during build. If it fails, try:
```bash
docker-compose build --no-cache
```

### Permission issues with volumes
Make sure data directories exist:
```bash
mkdir -p data memory_db chroma_db results
```

## Production Considerations

For production deployment:

1. **Use environment secrets** instead of `.env` file
2. **Add volume backups** for ChromaDB and memory_db
3. **Configure logging** in docker-compose
4. **Set resource limits**:
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '2'
         memory: 4G
   ```
5. **Use a reverse proxy** (nginx) in front of the API
6. **Enable HTTPS** with valid certificates
