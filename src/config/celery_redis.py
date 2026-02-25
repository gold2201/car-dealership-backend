import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.config.settings")

app = Celery("src")

app.config_from_object("django.conf:settings", namespace="CELERY")

app.autodiscover_tasks(
    [
        "src.apps.dealerships.tasks.purchase_task",
        "src.apps.dealerships.tasks.supplier_task",
        "src.apps.customers.tasks.customer_offer_task"
    ]
)
