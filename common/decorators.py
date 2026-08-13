"""
decorator is just a function that takes another function and returns a
wrapped version of it 
"""
# preserve orginal functions info after decoration
import functools
from common.exceptions import AMSException
from common.logger import logger

def log_action(action_name: str):

    def decorator(func):
        #preserves original functions name
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger.info("START  %s", action_name)
            try:
                result = func(*args, **kwargs)
                logger.info("OK     %s", action_name)
                return result
            except AMSException as exc:
                logger.warning("FAILED %s -> %s", action_name, exc)
                raise
            except Exception:
                logger.exception("CRASH  %s", action_name)
                raise

        return wrapper
    return decorator
