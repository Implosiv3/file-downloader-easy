from tests.common import AUDIO_FILENAME, VIDEO_FILENAME, IMAGE_FILENAME, AUDIO_URL, VIDEO_URL, IMAGE_URL
from pathlib import Path

import pytest


@pytest.mark.mandatory
@pytest.mark.asyncio
async def test_download_files():
    from file_downloader_easy import FileDownloader

    async with FileDownloader(
        do_follow_redirects = True
    ) as file_downloader:
        # Audio file
        audio_downloaded = await file_downloader.download_file(
            url = AUDIO_URL,
            output_filename = AUDIO_FILENAME
        )
        assert audio_downloaded.filename == AUDIO_FILENAME

        # Wrong extension that will be replaced when downloaded
        audio_downloaded = await file_downloader.download_file(
            url = AUDIO_URL,
            output_filename = 'test_files/test_audio.wav'
        )
        assert audio_downloaded.filename == AUDIO_FILENAME
        

        # Image file
        image_downloaded = await file_downloader.download_file(
            url = IMAGE_URL,
            output_filename = IMAGE_FILENAME
        )
        assert image_downloaded.filename == IMAGE_FILENAME

        # Wrong extension that will be replaced when downloaded
        image_downloaded = await file_downloader.download_file(
            url = IMAGE_URL,
            output_filename = 'test_files/test_image.bmp'
        )
        assert image_downloaded.filename == IMAGE_FILENAME


        # Video file
        video_downloaded = await file_downloader.download_file(
            url = VIDEO_URL,
            output_filename = VIDEO_FILENAME
        )
        assert video_downloaded.filename == VIDEO_FILENAME

        # Wrong extension that will be replaced when downloaded
        video_downloaded = await file_downloader.download_file(
            url = VIDEO_URL,
            output_filename = 'test_files/test_video.mov'
        )
        assert video_downloaded.filename == VIDEO_FILENAME


@pytest.mark.mandatory
@pytest.mark.asyncio
async def test_stream_file():
    from file_downloader_easy import FileDownloader
    
    VIDEO_URL = 'https://download.samplelib.com/mp4/sample-5s.mp4'
    VIDEO_FILENAME = 'test_files/test_chunk_video.mp4'

    chunks = []

    async with FileDownloader(
        do_follow_redirects = True
    ) as file_downloader:
        with open(VIDEO_FILENAME, 'wb') as f:
            async for chunk in file_downloader.stream_file(VIDEO_URL):
                f.write(chunk)
                chunks.append(chunk)

        assert len(chunks) > 0
        assert all(isinstance(c, bytes) for c in chunks)

        # Validate file stored by streaming chunks
        output_filename = Path(VIDEO_FILENAME)
        assert output_filename.is_file()
        assert output_filename.stat().st_size > 0