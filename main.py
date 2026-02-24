import argparse
import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

COMFYUI_URL = "http://localhost:8188"
WORKFLOW_PATH = Path(__file__).parent / "animal_labels.json"
OUTPUT_DIR = Path(__file__).parent / "generated"

adjectives = [
    "chubby",
    "tiny",
    "smug",
    "playful",
    "clumsy",
    "round",
    "grumpy",
    "cheerful",
    "sleepy",
    "wobbly",
    "derpy",
    "fluffy",
    "squishy",
    "bashful",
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
    "axolotl",
    "quokka",
    "shiba inu",
    "hedgehog",
    "penguin",
    "otter",
]
poses = [
    "laying flat on its belly in a sploot",
    "sitting upright and waving a paw",
    "wearing a tiny party hat",
    "peeking out from the bottom of the frame",
    "holding a small piece of fruit",
    "curled up into a perfect circle",
    "looking over its shoulder with a smile",
    "standing on tiptoes reaching for something just out of frame",
    "tucked into a tiny teacup with just its head poking out",
    "sneezing with its eyes squeezed shut",
    "holding a small steaming cup of coffee with both paws",
    "doing a little spin with one leg raised",
    "asleep standing up, leaning slightly to one side",
    "staring directly at the viewer with wide blank eyes",
]


def build_prompt_text(adj, animal, pose):
    return (
        f"A high-quality vector-style sticker of a {adj} {animal} for a label printer, {pose}. "
        "big round eyes, oversized head, small chubby body, soft rounded shapes, happy expression. "
        "Minimalist cartoon style, simple bold graphic, thick bold black outlines, solid white fills "
        "with smooth greyscale shading. Flat 2D graphic design, no texture, no halftone, isolated on "
        "a pure white background, simplified expressive facial features, playful and adorable aesthetic."
    )


def build_workflow(adj, animal, pose, seed):
    workflow = json.loads(WORKFLOW_PATH.read_text())
    workflow["45"]["inputs"]["text"] = build_prompt_text(adj, animal, pose)
    workflow["44"]["inputs"]["seed"] = seed
    return workflow


def queue_prompt(workflow):
    data = json.dumps({"prompt": workflow}).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFYUI_URL}/prompt",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())["prompt_id"]


def wait_for_completion(prompt_id):
    while True:
        with urllib.request.urlopen(f"{COMFYUI_URL}/history/{prompt_id}") as resp:
            history = json.loads(resp.read())
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(1)


def download_images(outputs, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    for node_output in outputs.values():
        for img in node_output.get("images", []):
            params = urllib.parse.urlencode(
                {
                    "filename": img["filename"],
                    "subfolder": img["subfolder"],
                    "type": img["type"],
                }
            )
            dest = out_dir / img["filename"]
            with urllib.request.urlopen(f"{COMFYUI_URL}/view?{params}") as resp:
                dest.write_bytes(resp.read())
            saved.append(img["filename"])
    return saved


def run_batch(batch_id, adj, animal, pose, seed):
    out_dir = OUTPUT_DIR / batch_id
    prompt_text = build_prompt_text(adj, animal, pose)
    workflow = build_workflow(adj, animal, pose, seed)

    print(f"[{batch_id}] Queuing: {adj} {animal} — {pose}")
    prompt_id = queue_prompt(workflow)

    print(f"[{batch_id}] Waiting for {prompt_id}...")
    result = wait_for_completion(prompt_id)

    images = download_images(result["outputs"], out_dir)
    print(f"[{batch_id}] Saved {len(images)} images to {out_dir}")

    params = {
        "batch_id": batch_id,
        "prompt_id": prompt_id,
        "adj": adj,
        "animal": animal,
        "pose": pose,
        "seed": seed,
        "prompt": prompt_text,
        "images": images,
    }
    (out_dir / "params.yaml").write_text(yaml.dump(params, default_flow_style=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("num_batches", type=int, help="Number of batches to generate")
    args = parser.parse_args()

    for i in range(args.num_batches):
        adj = random.choice(adjectives)
        animal = random.choice(animals)
        pose = random.choice(poses)
        seed = random.randint(0, 2**32 - 1)
        batch_id = f"{i:04d}_{adj}_{animal}".replace(" ", "_")
        run_batch(batch_id, adj, animal, pose, seed)


if __name__ == "__main__":
    main()
