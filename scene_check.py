"""Second AI (CLIP): judges the whole scene, for example kissing."""
import open_clip
import torch
from PIL import Image

BAD = [
    "two people kissing",
    "a couple in an intimate love scene in bed",
    "people having sex",
    "a naked person",
    "bare buttocks",
    "a person in lingerie posing seductively",
]
SAFE = [
    "people talking",
    "a close-up of one person's face",
    "a fully clothed person",
    "people hugging as friends",
    "an action scene",
    "a landscape or a city street",
    "a room with furniture",
    "a cartoon",
    "a computer desktop with text and menus",
]


class SceneChecker:
    def __init__(self):
        torch.set_num_threads(1)
        name = "ViT-B-32"
        self.model, _, self.prepare = open_clip.create_model_and_transforms(
            name, pretrained="laion2b_s34b_b79k")
        self.model.eval()
        with torch.no_grad():
            words = open_clip.get_tokenizer(name)(["a photo of " + t for t in BAD + SAFE])
            text = self.model.encode_text(words)
            self.text = text / text.norm(dim=-1, keepdim=True)

    def score(self, frame):
        """0 to 1: how much the picture looks like a scene to hide."""
        picture = self.prepare(Image.fromarray(frame[:, :, ::-1].copy())).unsqueeze(0)
        with torch.no_grad():
            image = self.model.encode_image(picture)
            image = image / image.norm(dim=-1, keepdim=True)
            chances = (100 * image @ self.text.T).softmax(dim=-1)[0]
        return float(chances[:len(BAD)].sum())
