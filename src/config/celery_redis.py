from celery import Celery

app = Celery(
    "redis",
    broker="redis://redis:6379/1",
    backend="redis://redis:6379/2",
)

app.conf.update(
    task_queues={
        "offers": {},
        "suppliers": {},
        "analytics": {}
    }
)

app.autodiscover_tasks()
