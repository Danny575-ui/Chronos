import time, logging
logger = logging.getLogger("chronos")
if not logger.handlers:
    h = logging.StreamHandler()
    fmt = logging.Formatter("%(asctime)s — %(levelname)s — %(message)s")
    h.setFormatter(fmt)
    logger.addHandler(h)
    logger.setLevel(logging.INFO)

def timeit(func):
    def wrapper(*a, **k):
        t0 = time.time()
        r = func(*a, **k)
        t1 = time.time()
        logger.info(f"{func.__name__} took {t1-t0:.2f}s")
        return r
    return wrapper
