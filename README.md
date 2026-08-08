# File downloader, but made easy

The __easiest way to download files__ from the Internet.

# Functionality
__Simplify the__ way you __download__ files __but also improve the amount of information__ we receive from the file that has been downloaded, as a `FileResource` instance.

# Usage
Here you have some examples:

1. Download an audio by giving the wrong file extension:
```
from file_downloader_easy import FileDownloader

# Create the context so its freed when done
async with FileDownloader(
    do_follow_redirects = True
) as file_downloader:
    # Download the audio file
    audio_downloaded = await file_downloader.download_file(
        url = 'https://download.samplelib.com/mp3/sample-3s.mp3',
        # Wrong file extension
        output_filename = 'test_files/test_audio.wav'
    )
    # The right extension has been preserved
    assert audio_downloaded.filename == 'test_files/test_audio.mp3'
```

2. Handle the content of a file that is streamed:
```
from file_downloader_easy import FileDownloader

# Create the context so its freed when done
async with FileDownloader(
    do_follow_redirects = True
) as file_downloader:
    # Open file to write
    with open(VIDEO_FILENAME, 'wb') as f:
        async for chunk in file_downloader.stream_file('https://download.samplelib.com/mp4/sample-5s.mp4'):
            # Do whatever you need
            f.write(chunk)
```