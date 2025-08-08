## Deploy as a web app

### Docker (any VM or Fly.io)
```bash
docker build -t bess-top5 .
docker run -p 8000:8000 bess-top5
# open http://localhost:8000
```

### Render
1. Create a new Web Service from this repo or zip. Runtime: Docker.
2. Exposes port 8000 automatically. Healthcheck: GET /top5

### Railway or Heroku
- Use the provided Procfile. Set Python 3.11 and `web` process.
