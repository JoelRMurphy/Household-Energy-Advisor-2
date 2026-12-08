# Handles image preprocessing and text recognition
# Supports appliance labels and specialized electricity meter OCR

import easyocr
import cv2
import numpy as np
import re

from functools import lru_cache

# Load and cache the OCR model


@lru_cache(maxsize=1)
def get_reader():

    return easyocr.Reader(["en"], gpu=False)


# Decode the uploaded image


def decode_image(image_bytes):

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8,
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR,
    )

    if image is None:

        raise ValueError("Unable to read the uploaded image.")

    return image


# Prepare images for general text recognition


def preprocess_image(image_bytes):

    image = decode_image(image_bytes)

    grayscale = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    enhanced_image = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8),
    ).apply(grayscale)

    return enhanced_image


# Extract general text from an image
# Used for appliance labels and manufacturer information


def extract_text(image_bytes):

    processed_image = preprocess_image(image_bytes)

    reader = get_reader()

    results = reader.readtext(processed_image)

    extracted_text = []

    for bounding_box, text, confidence in results:

        extracted_text.append(
            {
                "text": text,
                "confidence": float(confidence),
            }
        )

    return extracted_text


# Automatically identify possible meter display areas


def detect_meter_display(image):

    grayscale = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY,
    )

    blurred = cv2.GaussianBlur(
        grayscale,
        (5, 5),
        0,
    )

    edges = cv2.Canny(
        blurred,
        40,
        150,
    )

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (5, 3),
    )

    closed_edges = cv2.morphologyEx(
        edges,
        cv2.MORPH_CLOSE,
        kernel,
    )

    contours, _ = cv2.findContours(
        closed_edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    image_height, image_width = image.shape[:2]

    image_area = image_height * image_width

    candidates = []

    for contour in contours:

        x, y, width, height = cv2.boundingRect(contour)

        if height == 0:
            continue

        aspect_ratio = width / height

        area = width * height

        rectangularity = cv2.contourArea(contour) / max(area, 1)

        if (
            2.0 <= aspect_ratio <= 8.0
            and 0.005 * image_area <= area <= 0.30 * image_area
            and rectangularity >= 0.65
        ):

            candidates.append(
                {
                    "x": x,
                    "y": y,
                    "width": width,
                    "height": height,
                    "score": area * rectangularity,
                }
            )

    if not candidates:

        return None

    candidates.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    best_candidate = candidates[0]

    x = best_candidate["x"]
    y = best_candidate["y"]
    width = best_candidate["width"]
    height = best_candidate["height"]

    return image[y : y + height, x : x + width].copy()


# Manually crop the meter display using percentages


def crop_meter_display(
    image_bytes,
    left=0,
    top=0,
    right=100,
    bottom=100,
):

    image = decode_image(image_bytes)

    height, width = image.shape[:2]

    if not (0 <= left < right <= 100 and 0 <= top < bottom <= 100):

        raise ValueError("Invalid crop boundaries.")

    x1 = int(width * left / 100)
    x2 = int(width * right / 100)

    y1 = int(height * top / 100)
    y2 = int(height * bottom / 100)

    cropped_image = image[y1:y2, x1:x2]

    if cropped_image.size == 0:

        raise ValueError("The selected display area is empty.")

    return cropped_image.copy()


# Prepare the meter display using multiple enhancement methods


def preprocess_meter_display(display_image):

    if display_image is None or display_image.size == 0:

        raise ValueError("No valid meter display was provided.")

    if len(display_image.shape) == 3:

        grayscale = cv2.cvtColor(
            display_image,
            cv2.COLOR_BGR2GRAY,
        )

    else:

        grayscale = display_image.copy()

    # Enlarge small meter digits

    scale = max(
        1.0,
        min(
            4.0,
            160.0 / grayscale.shape[0],
        ),
    )

    enlarged = cv2.resize(
        grayscale,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC,
    )

    # Improve image contrast

    enhanced = cv2.createCLAHE(
        clipLimit=3.0,
        tileGridSize=(8, 8),
    ).apply(enlarged)

    # Reduce image noise

    denoised = cv2.bilateralFilter(
        enhanced,
        5,
        50,
        50,
    )

    # Sharpen the meter digits

    sharpening_kernel = np.array(
        [
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0],
        ],
        dtype=np.float32,
    )

    sharpened = cv2.filter2D(
        denoised,
        -1,
        sharpening_kernel,
    )

    # Convert the image to black and white

    _, thresholded = cv2.threshold(
        sharpened,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )

    # Create an inverted image

    inverted = cv2.bitwise_not(thresholded)

    return {
        "Grayscale": enlarged,
        "Enhanced": enhanced,
        "Sharpened": sharpened,
        "Thresholded": thresholded,
        "Inverted": inverted,
    }


# Identify possible numerical meter readings


def extract_meter_readings(results):

    possible_readings = []

    for result in results:

        text = result["text"]

        numbers = re.findall(
            r"\d+(?:\.\d+)?",
            text.replace(",", ""),
        )

        for number in numbers:

            reading = float(number)

            existing = next(
                (item for item in possible_readings if item["reading"] == reading),
                None,
            )

            candidate = {
                "reading": reading,
                "confidence": float(result["confidence"]),
                "original_text": text,
            }

            if existing is None:

                possible_readings.append(candidate)

            elif candidate["confidence"] > existing["confidence"]:

                existing.update(candidate)

    possible_readings.sort(
        key=lambda item: item["confidence"],
        reverse=True,
    )

    return possible_readings


# Recognize numerical digits from an isolated meter display


def recognize_meter_digits(display_image):

    processed_images = preprocess_meter_display(display_image)

    reader = get_reader()

    extracted_text = []

    for method, processed_image in processed_images.items():

        results = reader.readtext(
            processed_image,
            allowlist="0123456789.",
            detail=1,
            paragraph=False,
        )

        for bounding_box, text, confidence in results:

            cleaned_text = text.strip()

            cleaned_text = cleaned_text.replace(
                " ",
                "",
            )

            if not re.fullmatch(
                r"\d+(?:\.\d+)?",
                cleaned_text,
            ):

                continue

            extracted_text.append(
                {
                    "text": cleaned_text,
                    "confidence": float(confidence),
                    "processing_method": method,
                }
            )

    return extracted_text


# Scan an electricity meter and return possible readings


def scan_meter_reading(
    image_bytes,
    meter_type="Digital LCD Meter",
    crop_bounds=None,
):

    image = decode_image(image_bytes)

    # Pointer-based analogue meters require manual interpretation

    if meter_type == "Analogue Dial Meter":

        return {
            "status": "manual_required",
            "display_image": image,
            "readings": [],
            "raw_results": [],
            "message": (
                "Read the meter dials and enter " "the electricity reading manually."
            ),
        }

    # Use the manually selected display area when provided

    if crop_bounds is not None:

        display_image = crop_meter_display(
            image_bytes,
            **crop_bounds,
        )

    else:

        # Attempt automatic display detection

        display_image = detect_meter_display(image)

    # Prevent scanning unrelated meter information

    if display_image is None:

        return {
            "status": "crop_required",
            "display_image": None,
            "readings": [],
            "raw_results": [],
            "message": (
                "The meter display could not be located. "
                "Please manually select the display area "
                "or upload a close-up photograph."
            ),
        }

    # Extract numerical information from the selected display

    raw_results = recognize_meter_digits(display_image)

    possible_readings = extract_meter_readings(raw_results)

    # Keep candidates that meet the minimum confidence threshold

    reliable_readings = [
        reading for reading in possible_readings if reading["confidence"] >= 0.50
    ]

    if not reliable_readings:

        return {
            "status": "low_confidence",
            "display_image": display_image,
            "readings": [],
            "raw_results": raw_results,
            "message": (
                "A reliable meter reading could not be "
                "identified. Adjust the display area, "
                "upload a clearer image or enter "
                "the reading manually."
            ),
        }

    return {
        "status": "success",
        "display_image": display_image,
        "readings": reliable_readings,
        "raw_results": raw_results,
        "message": (
            "Possible meter readings detected. " "Verify the reading before saving."
        ),
    }
