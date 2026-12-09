from pathlib import Path


def check_file_format(path):
    """Check that a file is a .txt or .csv file.

    The file type is taken from the file extension (upper or lower case). The
    first line of the file, the header, must contain the delimiter for that type.

    Parameters
    ----------
    path : path of the data file to check.

    Returns
    -------
    str: the delimiter to read the file with: ``"\\t"`` for ``.txt`` files and ``","`` for ``.csv`` files.
       
    Raises
    ------
    ValueError
        If the extension is not ``.txt`` or ``.csv``, if the header does not contain the delimiter 
        (including an empty file), or if the file cannot
        be read as UTF-8 text.
    FileNotFoundError
        If the file does not exist.

    """

    path = Path(path)
    delimiters = {".txt": "\t", ".csv": ","}

    extension = path.suffix.lower()
    if extension not in delimiters:
        raise ValueError(
            f"Unexpected file extension {path.suffix!r} for {path.name}; "
            "expected .txt or .csv."
        )
    delimiter = delimiters[extension]

    try:
        with open(path, encoding="utf-8") as file:
            header = file.readline()
    except UnicodeDecodeError as error:
        raise ValueError(f"{path.name} could not be read as UTF-8 text.") from error

    if delimiter not in header:
        raise ValueError(
            f"{path.name}: the header does not contain the expected delimiter "
            f"{delimiter!r}."
        )
    return delimiter