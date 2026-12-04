"""Bound the response bodies read during external link checks."""

from contextlib import contextmanager
import time

import requests

MAX_DOWNLOAD_BYTES = 1024 * 1024
MAX_DOWNLOAD_SECONDS = 10.0
DOWNLOAD_CHUNK_SIZE = 64 * 1024


def close_redirect_body(response: requests.Response, **kwargs) -> None:
    # Requests normally drains the body before following Location. Only the headers are needed here.
    if response.is_redirect and response.headers['Location']:
        response.close()


class _BodyDeadlineReached(Exception):
    """Stop reading while preserving the response status."""


@contextmanager
def body_read_deadline(response, deadline, read_timeout):
    # urllib3's original http.client response owns the buffered socket reader. A single
    # iter_content chunk (or chunk header) can involve several reads from that socket.
    raw = response.raw._original_response.fp.raw
    sock = raw._sock
    readinto = raw.readinto

    def read_before_deadline(buffer):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise _BodyDeadlineReached()
        sock.settimeout(min(remaining, read_timeout))
        try:
            return readinto(buffer)
        except TimeoutError:
            if remaining <= read_timeout:
                raise _BodyDeadlineReached() from None
            raise

    raw.readinto = read_before_deadline
    try:
        yield
    except _BodyDeadlineReached:
        pass
    finally:
        del raw.readinto
        if sock.fileno() != -1:
            sock.settimeout(read_timeout)


def read_body_start(response: requests.Response, read_timeout: float) -> None:
    """Read a response's body until it ends or the download limits are reached, so a large or
    slow body can't hold up the check. What's read is discarded."""
    deadline = time.monotonic() + MAX_DOWNLOAD_SECONDS
    with body_read_deadline(response, deadline, read_timeout):
        downloaded = 0
        for chunk in response.iter_content(chunk_size=DOWNLOAD_CHUNK_SIZE):
            downloaded += len(chunk)
            if downloaded >= MAX_DOWNLOAD_BYTES or time.monotonic() >= deadline:
                break
