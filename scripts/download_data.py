"""Download the Ames Housing data and save an unmodified copy in data/raw/.

This is step 1 of the analysis

It only downloads; it does not change the file.
If the download fails but a copy was saved earlier, that copy is kept and used.

Example (from the project root):
    uv run python scripts/download_data.py \
        --url https://jse.amstat.org/v19n3/decock/AmesHousing.txt \
        --write-to data/raw/AmesHousing.txt
"""

from pathlib import Path
from urllib.request import urlretrieve

import click


@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="URL of the raw data file to download.",
)
@click.option(
    "--write-to",
    type=click.Path(dir_okay=False),
    required=True,
    help="File path to save the unmodified raw data to, e.g. data/raw/AmesHousing.txt.",
)
def main(url, write_to):
    """Download the raw data from URL and save it, unchanged, to WRITE_TO.
    \f
    The file is first downloaded to a temporary ``.part`` file and only
    replaces ``write_to`` once the download has finished. If the download
    fails but a copy was saved earlier, that copy is kept.

    Parameters
    ----------
    url : str
        Web address of the raw Ames Housing data file.
    write_to : str
        Path of the file to save the downloaded data in. Its folder is
        created if it does not exist.

    Returns
    -------
    None
        The data are written to ``write_to``.

    Raises
    ------
    click.ClickException
        If the download fails and there is no saved copy at ``write_to``.
    """
    write_to = Path(write_to)
    write_to.parent.mkdir(parents=True, exist_ok=True)
    temp_path = write_to.with_name(write_to.name + ".part")


    try:
        urlretrieve(url, temp_path)
        temp_path.replace(write_to)
        click.echo(f"Downloaded {url} to {write_to}")
    except Exception as error:
        if write_to.exists():
            click.echo(
                f"Download failed ({error}); keeping the copy already at {write_to}."
            )
        else:
            raise click.ClickException(
                f"Download failed ({error}) and there is no saved copy at {write_to}."
            )
    finally:
        temp_path.unlink(missing_ok=True)

if __name__ == "__main__":
    main()