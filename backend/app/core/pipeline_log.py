import logging


logger = logging.getLogger("app.pipeline")


def pipeline_log(message: str):
    print(message, flush=True)
    logger.info(message)
