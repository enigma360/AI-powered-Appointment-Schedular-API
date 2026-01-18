"""
Script to generate test images with appointment text for OCR testing
"""
from PIL import Image, ImageDraw, ImageFont
import os


def create_test_image(text, filename, width=800, height=400):
    """Create a test image with the given text"""

    # Create a white image
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)

    # Try to use a better font, fall back to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40)
        except:
            font = ImageFont.load_default()

    # Calculate text position (centered)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (width - text_width) // 2
    y = (height - text_height) // 2

    # Draw text in black
    draw.text((x, y), text, fill='black', font=font)

    # Save image
    image.save(filename)
    print(f"✅ Created: {filename}")


def main():
    """Generate multiple test images"""

    # Create test_images directory
    os.makedirs("test_images", exist_ok=True)

    test_cases = [
        ("Book dentist next Friday at 3pm", "test_images/appointment1.png"),
        ("book dentist nxt Friday @ 3 pm", "test_images/appointment2_noisy.png"),
        ("Need cardiology appointment tomorrow 10:30 AM", "test_images/cardiology.png"),
        ("ENT specialist next Monday 2pm", "test_images/ent.png"),
        ("Book pediatrician for child next week 11am", "test_images/pediatrics.png"),
        ("Orthopedic appointment Jan 20 at 14:00", "test_images/orthopedic.png"),
    ]

    print("Generating test images...")
    print("=" * 50)

    for text, filename in test_cases:
        create_test_image(text, filename)

    print("=" * 50)
    print(f"✅ Generated {len(test_cases)} test images in 'test_images/' folder")
    print("\nYou can now test these images using:")
    print('  curl -X POST "http://localhost:8000/api/step4/appointment" \\')
    print('    -F "image=@test_images/appointment1.png"')


if __name__ == "__main__":
    main()
