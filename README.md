# KnitNook 🧶 — Deployment Guide
## Containerized Python App on Google Cloud Run

---

## Project Structure

```
knitnook/
├── app.py                  # Flask web application
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container definition
├── .dockerignore           # Files to exclude from image
└── templates/              # HTML templates
    ├── base.html
    ├── index.html
    ├── shop.html
    ├── order.html
    ├── confirmation.html
    ├── orders.html
    └── custom.html
```

---

## Step 1 — Run locally (test before containerising)

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Visit http://localhost:8080 — you should see the KnitNook landing page.

---

## Step 2 — Build and test the Docker container

### 2a. Build the image

```bash
# From inside the knitnook/ folder
docker build -t knitnook .
```

### 2b. Run the container locally

```bash
docker run -p 8080:8080 knitnook
```

Visit http://localhost:8080 again — same app, now running inside a container.

### 2c. Inspect the running container (optional)

```bash
# List running containers
docker ps

# View logs
docker logs <container_id>

# Open a shell inside the container
docker exec -it <container_id> /bin/bash
```

### 2d. Stop the container

```bash
docker stop <container_id>
```

---

## Step 3 — Deploy to Google Cloud Run

### 3a. Prerequisites

1. Create a free Google Cloud account at https://cloud.google.com
2. Install the gcloud CLI: https://cloud.google.com/sdk/docs/install
3. Initialise and authenticate:

```bash
gcloud init
gcloud auth login
```

### 3b. Create a GCP project (or use an existing one)

```bash
# Create a new project
gcloud projects create knitnook-app --name="KnitNook"

# Set it as your active project
gcloud config set project knitnook-app
```

### 3c. Enable required APIs

```bash
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### 3d. Create an Artifact Registry repository

```bash
gcloud artifacts repositories create knitnook-repo \
  --repository-format=docker \
  --location=us-central1 \
  --description="KnitNook Docker images"
```

### 3e. Authenticate Docker with Google Cloud

```bash
gcloud auth configure-docker us-central1-docker.pkg.dev
```

### 3f. Tag and push the Docker image

```bash
# Tag the image
docker tag knitnook \
  us-central1-docker.pkg.dev/knitnook-app/knitnook-repo/knitnook:v1

# Push to Artifact Registry
docker push \
  us-central1-docker.pkg.dev/knitnook-app/knitnook-repo/knitnook:v1
```

### 3g. Deploy to Cloud Run

```bash
gcloud run deploy knitnook \
  --image=us-central1-docker.pkg.dev/knitnook-app/knitnook-repo/knitnook:v1 \
  --platform=managed \
  --region=us-central1 \
  --allow-unauthenticated \
  --port=8080 \
  --memory=256Mi \
  --cpu=1 \
  --max-instances=3
```

When it completes, Cloud Run prints a public URL like:
```
Service URL: https://knitnook-xxxxxxxxxx-uc.a.run.app
```

Open that URL — your app is live on the internet! 🎉

---

## Step 4 — Monitor the service

### View logs in real time

```bash
gcloud run services logs read knitnook --region=us-central1 --tail=50
```

Or open the Cloud Console:
https://console.cloud.google.com/run

### Check service details

```bash
gcloud run services describe knitnook --region=us-central1
```

### List all revisions

```bash
gcloud run revisions list --service=knitnook --region=us-central1
```

---

## Step 5 — Update the service (redeploy)

When you make code changes:

```bash
# Rebuild the image with a new version tag
docker build -t knitnook .

docker tag knitnook \
  us-central1-docker.pkg.dev/knitnook-app/knitnook-repo/knitnook:v2

docker push \
  us-central1-docker.pkg.dev/knitnook-app/knitnook-repo/knitnook:v2

# Deploy the new version — Cloud Run does a zero-downtime rollout
gcloud run deploy knitnook \
  --image=us-central1-docker.pkg.dev/knitnook-app/knitnook-repo/knitnook:v2 \
  --platform=managed \
  --region=us-central1
```

### Rollback to a previous revision if something breaks

```bash
# List revisions
gcloud run revisions list --service=knitnook --region=us-central1

# Roll traffic back to a previous revision
gcloud run services update-traffic knitnook \
  --to-revisions=knitnook-00001-xxx=100 \
  --region=us-central1
```

---

## App endpoints (for testing)

| Route | Description |
|---|---|
| `/` | Landing page |
| `/shop` | Product catalogue (filter by category) |
| `/order?product_id=1` | Place an order |
| `/custom` | Request a custom piece |
| `/orders` | Orders dashboard |
| `/health` | Health check (returns JSON) |
| `/api/products` | Products as JSON |
| `/api/orders` | Orders as JSON |

---

## Key concepts demonstrated

| Concept | Where |
|---|---|
| Web application | Flask app with routes, templates, JSON data |
| Containerisation | Dockerfile — packages app + dependencies |
| Container registry | Artifact Registry stores versioned images |
| Serverless deployment | Cloud Run manages scaling and infrastructure |
| Zero-downtime updates | New image → new revision → traffic shift |
| Monitoring | Cloud Run logs + console dashboard |

---

## Cost

Cloud Run free tier: **2 million requests/month**, 360,000 GB-seconds of memory.
This project runs entirely within the free tier.
