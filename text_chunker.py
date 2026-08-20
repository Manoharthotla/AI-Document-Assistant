import re


def split_text(
    text,
    chunk_size=800,
    chunk_overlap=150
):
    """
    Split document text into reasonably meaningful chunks.

    The function first tries to split on paragraphs/sentences
    instead of blindly cutting every 600 characters.
    """

    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()

    if not text:
        return []

    # Split around paragraphs
    paragraphs = re.split(r"\n\s*\n", text)

    chunks = []
    current = ""

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # If paragraph fits into current chunk
        if len(current) + len(paragraph) + 1 <= chunk_size:

            if current:
                current += "\n\n" + paragraph
            else:
                current = paragraph

        else:

            if current:
                chunks.append(current.strip())

            # Large paragraph
            if len(paragraph) > chunk_size:

                sentences = re.split(
                    r"(?<=[.!?])\s+",
                    paragraph
                )

                current = ""

                for sentence in sentences:

                    if (
                        len(current)
                        + len(sentence)
                        + 1
                        <= chunk_size
                    ):

                        current += (
                            " " + sentence
                            if current
                            else sentence
                        )

                    else:

                        if current:
                            chunks.append(
                                current.strip()
                            )

                        current = sentence

            else:
                current = paragraph

    if current:
        chunks.append(current.strip())

    # Add overlap
    final_chunks = []

    for i, chunk in enumerate(chunks):

        if i == 0:

            final_chunks.append(chunk)

        else:

            previous = chunks[i - 1]

            overlap_text = previous[
                max(
                    0,
                    len(previous) - chunk_overlap
                ):
            ]

            combined = (
                overlap_text
                + "\n"
                + chunk
            )

            final_chunks.append(
                combined.strip()
            )

    return final_chunks