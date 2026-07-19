from label_extraction import extract_label
from ocr_text_detection import ocr_extract_label
from ocr_output_formatting import normalize_identifier
from config_handler import ConfigHandler

import os


def main():
    input_folder = ConfigHandler().handle_config("PATHS", "InFolder")[0]
    output_folder = ConfigHandler().handle_config("PATHS", "OutFolder")[0]

    if not os.path.isdir(output_folder):
        os.makedirs(output_folder)

    file_list = [
        file
        for file in os.listdir(input_folder)
        if file.endswith(".tif") or file.endswith(".tiff")
    ]

    file_list_len = len(file_list)
    print(f"Number of TIFF files in {input_folder}: {file_list_len}")

    progress_counter = 1

    for filename in file_list:
        file = os.path.join(input_folder, filename)
        print(f"{progress_counter}/{file_list_len}\nFilename: {filename}")

        image = extract_label(file)
        ocr_result = ocr_extract_label(image)
        print(f"OCR result: {ocr_result}")
        try:
            new_namestem = normalize_identifier(ocr_result["raw"], "YYBXXXXX", "B")
            new_filename = f"{new_namestem}.tif"

            # dynamic renaming
            suffix_counter = 1
            if new_filename not in os.listdir(output_folder):
                os.rename(file, os.path.join(output_folder, new_filename))
                suffix_counter = 0
            while True and suffix_counter != 0:
                new_filename = f"{new_namestem}_{suffix_counter:02d}.tif"
                if new_filename not in os.listdir(output_folder):
                    os.rename(file, os.path.join(output_folder, new_filename))
                    break
                suffix_counter += 1
            print(f"New filename: {new_filename}")

        except Exception as e:
            print(f"Unable to format the OCR output; Exception: {e}")

        progress_counter += 1


if __name__ == "__main__":
    main()
