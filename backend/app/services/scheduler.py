from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging
import asyncio

from ..database import SessionLocal
from ..models import Pipeline
from ..services.pipeline_executor import PipelineExecutor

logger = logging.getLogger(__name__)


class SchedulerService:
    """Service for managing scheduled pipeline executions"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.scheduler.start()
        self.job_ids: Dict[int, str] = {}  # pipeline_id -> job_id
    
    def schedule_pipeline(self, pipeline: Pipeline, db: Session):
        """Schedule a pipeline for execution"""
        # Remove existing job if any
        if pipeline.id in self.job_ids:
            self.unschedule_pipeline(pipeline.id)
        
        if not pipeline.enabled:
            return
        
        schedule_config = pipeline.schedule_config or {}
        cron_expression = schedule_config.get("expression")
        
        if not cron_expression:
            logger.warning(f"Pipeline {pipeline.id} has no schedule expression")
            return
        
        # Parse cron expression (format: "minute hour day month day_of_week")
        parts = cron_expression.split()
        if len(parts) != 5:
            logger.error(f"Invalid cron expression: {cron_expression}")
            return
        
        minute, hour, day, month, day_of_week = parts
        
        # Create cron trigger
        trigger = CronTrigger(
            minute=minute,
            hour=hour,
            day=day,
            month=month,
            day_of_week=day_of_week,
            timezone=schedule_config.get("timezone", "UTC")
        )
        
        # Create job
        job_id = f"pipeline_{pipeline.id}"
        
        async def execute_job():
            """Async job function"""
            from ..database import SessionLocal
            db_session = SessionLocal()
            try:
                executor = PipelineExecutor(db_session)
                await executor.execute_pipeline(pipeline.id)
            except Exception as e:
                logger.error(f"Error executing scheduled pipeline {pipeline.id}: {e}")
            finally:
                db_session.close()
        
        self.scheduler.add_job(
            execute_job,
            trigger=trigger,
            id=job_id,
            replace_existing=True
        )
        
        self.job_ids[pipeline.id] = job_id
        logger.info(f"Scheduled pipeline {pipeline.id} with expression: {cron_expression}")
    
    def unschedule_pipeline(self, pipeline_id: int):
        """Unschedule a pipeline"""
        if pipeline_id in self.job_ids:
            job_id = self.job_ids[pipeline_id]
            try:
                self.scheduler.remove_job(job_id)
                del self.job_ids[pipeline_id]
                logger.info(f"Unscheduled pipeline {pipeline_id}")
            except Exception as e:
                logger.error(f"Error unscheduling pipeline {pipeline_id}: {e}")
    
    def reschedule_all(self, db: Session):
        """Reschedule all enabled pipelines"""
        pipelines = db.query(Pipeline).filter(Pipeline.enabled == True).all()
        for pipeline in pipelines:
            self.schedule_pipeline(pipeline, db)
    
    def get_job_status(self, pipeline_id: int) -> Dict[str, Any]:
        """Get status of a scheduled job"""
        if pipeline_id not in self.job_ids:
            return {"scheduled": False}
        
        job_id = self.job_ids[pipeline_id]
        job = self.scheduler.get_job(job_id)
        
        if not job:
            return {"scheduled": False}
        
        return {
            "scheduled": True,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
            "job_id": job_id
        }
    
    def shutdown(self):
        """Shutdown the scheduler"""
        self.scheduler.shutdown()


# Global scheduler instance
scheduler_service = SchedulerService()

