import logging

from redis import Redis
from rq import Connection, Queue, Worker

import app.models  # noqa: F401
from app.core.config import settings
from app.workers.price_alerts import run_and_reschedule

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")

listen = ["alerts", "default"]


def main():
    redis_conn = Redis.from_url(settings.REDIS_URL)

    alerts_queue = Queue("alerts", connection=redis_conn)
    alerts_queue.enqueue(run_and_reschedule)

    with Connection(redis_conn):
        worker = Worker([Queue(name) for name in listen])
        worker.work(with_scheduler=True)


if __name__ == "__main__":
    main()
