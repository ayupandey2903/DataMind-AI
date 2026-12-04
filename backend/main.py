from fastapi import FastAPI

# Create our FastAPI application
app = FastAPI(
    title="DataMind AI",
    description="AI-powered Data Analytics and Machine Learning Platform",
    version="0.1.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
        "auto_configure": False
    }
)


# Home endpoint
@app.get("/")
def home():
    return {
        "application": "DataMind AI",
        "version": "0.1.0",
        "status": "running",
        "message": "Welcome to DataMind AI"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
