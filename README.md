# ETL Platform - Dolphin to Voluum Integration

A web-based ETL (Extract, Transform, Load) platform for automating data synchronization between APIs, specifically designed for Dolphin (Facebook Ads) to Voluum integration.

## Features

- **Data Source Management**: Configure multiple API sources with various authentication methods
- **Transformation Engine**: Apply field mappings, filters, calculations, and custom Python scripts
- **Destination Configuration**: Set up API destinations (e.g., Voluum) with field mapping
- **Visual Pipeline Builder**: Drag-and-drop interface using React Flow to visualize data flows
- **Automated Scheduling**: Built-in scheduler using APScheduler with cron-like expressions
- **Execution History**: Track all pipeline executions with detailed logs
- **Dashboard**: Monitor pipeline status, execution history, and metrics

## Technology Stack

### Backend
- FastAPI (Python)
- SQLAlchemy (ORM)
- SQLite (Database)
- APScheduler (Job scheduling)
- httpx (Async HTTP client)

### Frontend
- React 18
- React Flow (Visual flowcharts)
- Vite (Build tool)
- Monaco Editor (Code editor)
- Axios (HTTP client)

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

5. Update `.env` with your configuration:
```
DATABASE_URL=sqlite:///./etl_platform.db
ENCRYPTION_KEY=your-encryption-key-here
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

6. Run the backend server:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Usage

### 1. Configure Data Sources

Navigate to the "Sources" page and add your API sources (e.g., Dolphin API):
- Enter the API URL
- Select authentication type (API Key, Bearer Token, Basic Auth)
- Provide credentials

### 2. Create Transformations

Go to "Transformations" to create data transformation steps:
- **Field Mapping**: Map source fields to destination fields
- **Filter**: Filter records based on conditions
- **Calculate**: Add calculated fields
- **Custom Script**: Write Python scripts for complex transformations

### 3. Configure Destinations

Set up your destination API (e.g., Voluum):
- Enter the API URL
- Configure authentication
- Set up field mapping

### 4. Build Pipelines

Use the "Pipelines" page to:
- Create a new pipeline
- Select source and destination
- Add transformations in order
- Configure schedule (cron expression)
- Enable/disable the pipeline

### 5. Monitor Executions

View execution history and logs in:
- Dashboard: Overview of all pipelines and recent executions
- Logs page: Detailed execution logs

## API Endpoints

### Sources
- `GET /api/sources` - List all sources
- `POST /api/sources` - Create a source
- `GET /api/sources/{id}` - Get a source
- `PUT /api/sources/{id}` - Update a source
- `DELETE /api/sources/{id}` - Delete a source

### Transformations
- `GET /api/transformations` - List all transformations
- `POST /api/transformations` - Create a transformation
- `GET /api/transformations/{id}` - Get a transformation
- `PUT /api/transformations/{id}` - Update a transformation
- `DELETE /api/transformations/{id}` - Delete a transformation

### Destinations
- `GET /api/destinations` - List all destinations
- `POST /api/destinations` - Create a destination
- `GET /api/destinations/{id}` - Get a destination
- `PUT /api/destinations/{id}` - Update a destination
- `DELETE /api/destinations/{id}` - Delete a destination

### Pipelines
- `GET /api/pipelines` - List all pipelines
- `POST /api/pipelines` - Create a pipeline
- `GET /api/pipelines/{id}` - Get a pipeline
- `PUT /api/pipelines/{id}` - Update a pipeline
- `DELETE /api/pipelines/{id}` - Delete a pipeline
- `GET /api/pipelines/{id}/flow` - Get pipeline flowchart
- `POST /api/pipelines/{id}/execute` - Manually execute a pipeline
- `POST /api/pipelines/{id}/start` - Start scheduling a pipeline
- `POST /api/pipelines/{id}/stop` - Stop scheduling a pipeline
- `GET /api/pipelines/{id}/status` - Get pipeline status

### Executions
- `GET /api/executions` - List executions (optional: `?pipeline_id={id}`)
- `GET /api/executions/{id}` - Get execution details

## Cron Expression Format

The scheduler uses standard cron expressions:
```
minute hour day month day_of_week
```

Examples:
- `*/5 * * * *` - Every 5 minutes
- `0 */1 * * *` - Every hour
- `0 0 * * *` - Daily at midnight
- `0 0 * * 0` - Weekly on Sunday

## Security Considerations

- Credentials are encrypted in the database using Fernet encryption
- Custom Python scripts run in a sandboxed environment with limited builtins
- Input validation on all API endpoints
- CORS configured for frontend access

## Docker Deployment

### Quick Start with Docker Compose

The easiest way to run the application is using Docker Compose:

1. Create a `.env` file in the root directory (optional, defaults will be used):
```bash
ENCRYPTION_KEY=your-secure-encryption-key-here
```

2. Start the backend service:
```bash
docker compose up -d
```

3. The backend will be available at `http://localhost:8000`

4. To view logs:
```bash
docker compose logs -f backend
```

5. To stop the services:
```bash
docker compose down
```

The database (SQLite) and logs will be persisted in `backend/data/` and `backend/logs/` directories.

### Manual Docker Build

If you prefer to build the Docker image manually:

```bash
cd backend
docker build -t etl-platform-backend .
docker run -p 8000:8000 -v $(pwd)/data:/app/data -v $(pwd)/logs:/app/logs etl-platform-backend
```

## Deployment

### Backend
The backend can be deployed using:
- Docker Compose (recommended for development)
- Gunicorn/Uvicorn for production
- Any cloud platform (AWS, GCP, Azure, etc.)

### Frontend
Build the frontend for production:
```bash
cd frontend
npm run build
```

Serve the `dist` folder using any static file server or integrate with the backend.

## License

This project is provided as-is for the freelancer opportunity.

