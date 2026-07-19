from config_handler import ConfigHandler

import re

DELIMITERS = ConfigHandler().handle_config("FORMATTING", "Delimiters")[0].split(",")
YEAR_FORMATS = ConfigHandler().handle_config("FORMATTING", "YearFormats")[0].split(",")
YEAR_POSITIONS = (
    ConfigHandler().handle_config("FORMATTING", "YearPositions")[0].split(",")
)


DELIMITER_ALIASES = {
    "/": {"/", "1", "I", "L", "|"},
    "B": {"B", "8"},
}


def normalize_identifier(
    ocr_text: str,
    out_format: str,
    out_delimitor: str,
) -> str:
    """
    Recognize any identifier format defined in the configuration and
    convert it to the requested output format.

    Config examples:
        delimiter=B, year_format=YY, year_position=LEFT
            -> YYBXXXXX

        delimiter=/, year_format=YY, year_position=RIGHT
            -> XXXXX/YY
    """
    text = re.sub(r"\s+", "", str(ocr_text)).upper()

    delimiters = [str(value).strip().upper() for value in DELIMITERS]
    year_formats = [str(value).strip().upper() for value in YEAR_FORMATS]
    year_positions = [str(value).strip().upper() for value in YEAR_POSITIONS]

    if not (len(delimiters) == len(year_formats) == len(year_positions)):
        raise ValueError(
            "Delimiters, YearFormats and YearPositions must contain "
            "the same number of entries."
        )

    candidates: list[tuple[str, str, int]] = []

    for delimiter, year_format, year_position in zip(
        delimiters,
        year_formats,
        year_positions,
        strict=True,
    ):
        year_length = len(year_format)

        aliases = DELIMITER_ALIASES.get(
            delimiter,
            {delimiter},
        )

        if year_position == "LEFT":
            # YYBXXXXX
            delimiter_index = year_length

            if len(text) <= delimiter_index:
                continue

            observed_delimiter = text[delimiter_index]
            year = text[:delimiter_index]
            identifier_number = text[delimiter_index + 1 :]

        elif year_position == "RIGHT":
            # XXXXX/YY
            delimiter_index = len(text) - year_length - 1

            if delimiter_index < 1:
                continue

            observed_delimiter = text[delimiter_index]
            identifier_number = text[:delimiter_index]
            year = text[delimiter_index + 1 :]

        else:
            raise ValueError(f"Unsupported year position: {year_position!r}")

        if observed_delimiter not in aliases:
            continue

        if len(year) != year_length:
            continue

        if not year.isdigit() or not identifier_number.isdigit():
            continue

        correction_cost = int(observed_delimiter != delimiter)

        candidates.append((identifier_number, year, correction_cost))

    if not candidates:
        raise ValueError(
            f"OCR output does not match any configured format: {ocr_text!r}"
        )

    minimum_cost = min(candidate[2] for candidate in candidates)

    best_candidates = {
        (number, year) for number, year, cost in candidates if cost == minimum_cost
    }

    if len(best_candidates) > 1:
        raise ValueError(
            f"Ambiguous OCR output {ocr_text!r}; possible values: "
            f"{sorted(best_candidates)}"
        )

    identifier_number, year = next(iter(best_candidates))

    number_length = out_format.upper().count("X")
    output_year_length = out_format.upper().count("Y")

    if number_length == 0 or output_year_length == 0:
        raise ValueError(f"Invalid output format: {out_format!r}")

    if len(identifier_number) > number_length:
        raise ValueError(
            f"Identifier number {identifier_number!r} exceeds "
            f"the requested output length of {number_length}."
        )

    if len(year) > output_year_length:
        raise ValueError(
            f"Year {year!r} exceeds the requested output length "
            f"of {output_year_length}."
        )

    identifier_number = identifier_number.zfill(number_length)

    if out_format.upper().startswith("Y"):
        return f"{year}{out_delimitor}{identifier_number}"

    return f"{identifier_number}{out_delimitor}{year}"
