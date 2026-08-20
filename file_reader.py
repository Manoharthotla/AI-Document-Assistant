import os

from pypdf import PdfReader
from docx import Document
from pptx import Presentation
import pandas as pd


def read_file(uploaded_file):

    file_name = uploaded_file.name.lower()
    extension = os.path.splitext(file_name)[1]

    # TXT
    if extension == ".txt":

        return uploaded_file.getvalue().decode(
            "utf-8",
            errors="ignore"
        )

    # PDF
    elif extension == ".pdf":

        reader = PdfReader(uploaded_file)

        pages = []

        for page in reader.pages:

            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages)

    # DOCX
    elif extension == ".docx":

        document = Document(uploaded_file)

        text = []

        for paragraph in document.paragraphs:

            if paragraph.text.strip():
                text.append(paragraph.text)

        # Also read tables
        for table in document.tables:

            for row in table.rows:

                row_text = []

                for cell in row.cells:
                    row_text.append(cell.text)

                text.append(" | ".join(row_text))

        return "\n".join(text)

    # Excel
    elif extension in [".xlsx", ".xls"]:

        sheets = pd.read_excel(
            uploaded_file,
            sheet_name=None
        )

        text = []

        for sheet_name, dataframe in sheets.items():

            text.append(
                f"Sheet: {sheet_name}"
            )

            text.append(
                dataframe.to_string(index=False)
            )

        return "\n".join(text)

    # CSV
    elif extension == ".csv":

        dataframe = pd.read_csv(
            uploaded_file
        )

        return dataframe.to_string(
            index=False
        )

    # PowerPoint
    elif extension == ".pptx":

        presentation = Presentation(
            uploaded_file
        )

        text = []

        for slide_number, slide in enumerate(
            presentation.slides,
            start=1
        ):

            text.append(
                f"Slide {slide_number}:"
            )

            for shape in slide.shapes:

                if hasattr(shape, "text"):

                    if shape.text.strip():

                        text.append(
                            shape.text
                        )

        return "\n".join(text)

    else:

        raise ValueError(
            f"Unsupported file format: {extension}"
        )