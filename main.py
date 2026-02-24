import random

# Lists for variety while maintaining the B&W Label aesthetic
adjectives = [
    "chubby",
    "tiny",
    "smug",
    "playful",
    "clumsy",
    "round",
    "grumpy",
    "cheerful",
]
animals = [
    "corgi",
    "duck",
    "capybara",
    "red panda",
    "kitten",
    "bunny",
    "frog",
    "hamster",
]
poses = [
    "laying flat on its belly in a sploot",
    "sitting upright and waving a paw",
    "wearing a tiny party hat",
    "peeking out from the bottom of the frame",
    "holding a small piece of fruit",
    "curled up into a perfect circle",
    "looking over its shoulder with a smile",
]


def generate_label_prompt():

    # Pick one from each
    adj = random.choice(adjectives)
    animal = random.choice(animals)
    pose = random.choice(poses)

    # The Master Template optimized for Black & White Label Printers
    template = (
        f"A high-quality vector-style sticker of a {adj} {animal} for a label printer, {pose}. "
        "Minimalist cartoon style, simple bold graphic, thick bold black outlines, solid white fills with smooth greyscale shading. Flat 2D graphic design, no texture, no halftone, isolated on a pure white background, simplified expressive facial features, playful and adorable aesthetic."
    )

    return template


def main():
    for i in range(5):
        print(f"Prompt {i + 1}: {generate_label_prompt()}")


if __name__ == "__main__":
    main()
