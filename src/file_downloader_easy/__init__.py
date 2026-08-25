from file_downloader_easy.utils import _ensure_parent_directory
from httpx_easy.utils import async_response_to_file
from httpx_easy.client import AsyncHttpClient
from file_easy.dataclasses.file_resource_factory import FileResourceFactory
from file_easy import FileResource
from contextlib import contextmanager
from pathlib import Path
from typing import Union

import secrets
import string
import warnings


class FileDownloader:
    """
    Class to download different types of
    resources from the internet.

    You can use it within a context like this:
    ```
    async with FileDownloader() as file_downloader:
    ```
    """

    def __init__(
        self,
        do_follow_redirects: bool = False
    ):
        self.client: AsyncHttpClient = AsyncHttpClient(
            do_follow_redirects = do_follow_redirects
        )
        """
        The `AsyncHttpClient` instance that will
        navigate through the internet to download
        the files we need.
        """


    def __del__(
        self
    ):
        if not self.client.is_closed:
            warnings.warn(
                'HttpClient was not properly closed'
            )


    async def __aenter__(
        self
    ):
        return self


    async def __aexit__(
        self,
        exc_type,
        exc,
        tb
    ):
        await self.close()


    async def close(
        self
    ):
        """
        Close this instance and the client.
        """
        await self.client.close()


    async def download_file(
        self,
        url: str,
        headers: Union[dict, None] = None,
        params: Union[dict, None] = None,
        output_filename: Union[str, None] = None
    ) -> FileResource:
        """
        Download the file from the given `url` and save
        it locally respecting the `output_filename` file
        name, if provided, as much as possible.

        The original extension will replace the one that
        the `output_filename` includes if it is different.
        """
        output_filename = (
            output_filename
            if output_filename is not None else
            # 8 random characters
            ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(8))
        )

        return await self._get_file(
            url = url,
            headers = headers,
            params = params,
            output_filename = output_filename
        )
    

    async def get_file(
        self,
        url: str,
        headers: Union[dict, None] = None,
        params: Union[dict, None] = None
    ) -> FileResource:
        """
        Get the file from the given `url` and return
        the information as a `FileResource` instance.
        """
        return await self._get_file(
            url = url,
            headers = headers,
            params = params,
            output_filename = None
        )
    

    # TODO: Is this method needed (?)
    async def stream_file(
        self,
        url: str,
        chunk_size: int = 8192
    ):
        """
        Stream the file from the given `url` by using
        the `chunk_size` provided.
        """
        async with await self.client.get.stream(
            url = url
        ) as response:
            async for chunk in response.aiter_bytes(
                chunk_size = chunk_size
            ):
                yield chunk


    def _get_file_resource_from_httpx_response(
        self,
        response: 'httpx.Response',
        output_filename: Union[str, None] = None
    ) -> FileResource:
        """
        *For internal use only*

        Get a `FileResource` instance including the
        information of the file obtained from the
        `response` provided.
        """
        return FileResourceFactory.from_httpx_response(
            response = response,
            output_filename = output_filename
        )


    async def _get_file(
        self,
        url: str,
        headers: Union[dict, None] = None,
        params: Union[dict, None] = None,
        output_filename: Union[str, None] = None
    ) -> FileResource:
        """
        *For internal use only*

        Get the file from the `url` provided, if possible,
        and download it to the `output_filename` provided,
        if given, or just return the file in memory if not.

        This method will load the whole file in memory,
        which could be not recommended.

        The file will be always returned as a `FileResource`
        instance.
        """
        async with await self.client.get.stream(
            url = url,
            headers = headers,
            params = params
        ) as response:
            file_resource = self._get_file_resource_from_httpx_response(
                response = response,
                output_filename = output_filename
            )

            # Persist locally
            if output_filename is not None:
                # TODO: We need to maintain the whole route, it
                # could be 'test_files/blabla.mp4' and we are
                # removing the 'test_files' part...
                output_filename = file_resource.filename

                destination = Path(
                    output_filename
                )

                _ensure_parent_directory(output_filename)

                output_filename = str(destination).replace('\\', '/')
                
                await async_response_to_file(
                    response = response,
                    filename = output_filename
                )

                return file_resource
            
            # Force read to have the content in memory
            # TODO: This should be avoided and streamed
            await response.aread()

            # TODO: Is this too risky due to size (?)
            file_resource.raw_content = response.content

            return file_resource

    
    @contextmanager
    def follow_redirects(
        self,
        do_follow_redirects: bool = True
    ):
        """
        Method to be used within a context to force the
        `follow_redirects` of the client to the value
        that is provided as `do_follow_redirects`.

        You can use it like this:
        ```
        with self.follow_redirects(True):
            ...
        ```
        or like this:
        ```
        with self.follow_redirects(False):
            ...
        ```
        """
        # TODO: Maybe this is doing something weird because
        # of how the `.client` property is managed
        previous_value = self.client.client.follow_redirects

        self.client.client.follow_redirects = do_follow_redirects

        try:
            yield

        finally:
            self.client.client.follow_redirects = previous_value