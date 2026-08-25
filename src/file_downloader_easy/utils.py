from httpx_easy.client import AsyncHttpClient
from httpx_easy.utils import download_file
from pathlib import Path


CHUNK_SIZE = 8192


async def stream_file(
    url: str,
    chunk_size: int = CHUNK_SIZE
):
    """
    To use this method you can do this:
    ```
    chunks = [
        chunk
        async for chunk in stream_file(url)
    ]
    ```
    """
    async with AsyncHttpClient(do_follow_redirects = True) as client:
        async with await client.get.stream(
            url = url
        ) as response:
            async for chunk in response.aiter_bytes(
                chunk_size = chunk_size
            ):
                yield chunk


def _ensure_parent_directory(
    filename: str
):
    """
    Ensure that the `filename` has his parent
    directory existing so we can create the file.
    """
    Path(filename).parent.mkdir(
        parents = True,
        exist_ok = True
    )


__all__ = [
    'stream_file',
    'download_file',
    '_ensure_parent_directory'
]