import cv2
import numpy as np
import json
import argparse
import os
import glob

def process_image(image_path, tolerance):
    # 1. Load image with alpha channel (IMREAD_UNCHANGED)
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)

    if img is None or img.shape[2] != 4:
        print(f"Skipping {image_path}: Must be a PNG with an alpha channel.")
        return

    h, w = img.shape[:2]

    # 2. Extract Alpha channel and create a mask
    # Everything with alpha > 10 is treated as a solid object
    alpha_channel = img[:, :, 3]
    _, mask = cv2.threshold(alpha_channel, 10, 255, cv2.THRESH_BINARY)

    # 3. Find the external contour
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        print(f"Skipping {image_path}: No opaque pixels found.")
        return

    # Select the largest contour (ignores potential background compression artifacts)
    main_contour = max(contours, key=cv2.contourArea)

    # 4. Simplify the contour (Resolution control)
    # epsilon is the maximum distance from the original contour.
    # Higher multiplier (tolerance) = fewer vertices.
    epsilon = tolerance * cv2.arcLength(main_contour, True)
    approx_polygon = cv2.approxPolyDP(main_contour, epsilon, True)

    # 5. Normalize and transform coordinates
    vertices = []
    for point in approx_polygon:
        px, py = point[0]

        # Normalize to [-0.5, 0.5] range, where (0,0) is the center of the image.
        # Invert Y axis (0.5 - ...) to match WebGL coordinate system standard.
        nx = (px / w) - 0.5
        ny = 0.5 - (py / h)

        vertices.append({"x": round(nx, 4), "y": round(ny, 4)})

    # 6. Build JSON structure
    base_name = os.path.splitext(os.path.basename(image_path))[0]
    output_data = {
        "texture": os.path.basename(image_path),
        "collider": {
            "type": "POLYGON",
            "vertices": vertices
        }
    }

    # 7. Save to file using the {image_name}-hitbox.json format
    output_filename = f"{base_name}-hitbox.json"
    output_path = os.path.join(os.path.dirname(image_path), output_filename)

    with open(output_path, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"Success! Saved hitbox with {len(vertices)} vertices to: {output_path}")

def main():
    parser = argparse.ArgumentParser(description='Generate normalized polygon hitboxes from PNG files for WebGL.')
    parser.add_argument('-f', '--file', help='Path to a single PNG file.')
    parser.add_argument('-d', '--dir', help='Directory path to process all PNG files (overwrites existing JSONs).')
    parser.add_argument('-t', '--tolerance', type=float, default=0.01,
                        help='Simplification tolerance. Default: 0.01. Higher = fewer vertices.')

    args = parser.parse_args()

    if args.dir:
        search_pattern = os.path.join(args.dir, '*.png')
        png_files = glob.glob(search_pattern)
        if not png_files:
            print(f"No PNG files found in directory: {args.dir}")
            return

        print(f"Found {len(png_files)} PNG files. Starting batch processing...")
        for file_path in png_files:
            process_image(file_path, args.tolerance)
    elif args.file:
        process_image(args.file, args.tolerance)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()