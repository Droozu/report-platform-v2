from tenacity import retry, stop_after_attempt, wait_exponential_jitter

def retry_policy():
    return retry(
        reraise=True,
        stop=stop_after_attempt(5),
        wait=wait_exponential_jitter(initial=1, max=20),
    )
