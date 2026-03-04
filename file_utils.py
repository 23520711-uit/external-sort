"""
file_utils.py

Utility functions for binary file operations
used in External Merge Sort.
"""

import struct


def read_chunk(file_obj, chunk_size):
    """
    Read a chunk of doubles from binary file.

    Parameters
    ----------
    file_obj : file
        Opened binary file object.
    chunk_size : int
        Number of elements to read.

    Returns
    -------
    list[float]
        List of numbers read.
    """
    chunk = []
    for _ in range(chunk_size):
        b = file_obj.read(8)
        if not b:
            break
        chunk.append(struct.unpack("d", b)[0])
    return chunk


def write_numbers(file_path, numbers):
    """
    Write list of doubles to binary file.

    Parameters
    ----------
    file_path : str
        Output file path.
    numbers : list[float]
        Numbers to write.
    """
    with open(file_path, "wb") as f:
        for num in numbers:
            f.write(struct.pack("d", num))