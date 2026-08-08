class DownloadError(
    Exception
):
    pass


class FileNotFoundErrorHTTP(
    DownloadError
):
    pass


class ForbiddenFileError(
    DownloadError
):
    pass