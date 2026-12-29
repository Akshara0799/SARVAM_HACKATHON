"""Find the face in each frame, and build the mask that blends the new mouth in."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

# MediaPipe Face Mesh point numbers.
NASION, NOSE_TIP = 168, 4
FACE_OVAL = [
    10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377,
    152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109,
]  # fmt: skip


@dataclass
class Face:
    box: np.ndarray  # x1, y1, x2, y2
    oval: np.ndarray  # outline of the face, (36, 2)


def face_from_landmarks(points: np.ndarray) -> Face:
    """The crop MuseTalk was trained on.

    Its vertical centre is two thirds of the way down the nose, its bottom is the
    chin, and its top is the same distance above the centre.
    """
    oval = points[FACE_OVAL]
    centre = points[NASION, 1] + (points[NOSE_TIP, 1] - points[NASION, 1]) * 2 / 3
    bottom = oval[:, 1].max()
    box = [oval[:, 0].min(), centre - (bottom - centre), oval[:, 0].max(), bottom]
    return Face(np.array(box, dtype=np.float64), oval.astype(np.float64))


class FaceTracker:
    """Runs MediaPipe over a video. Call `track` once per video."""

    def __init__(self, model_path: Path):
        self.model_path = model_path

    def track(self, frames, fps: float) -> list[Face | None]:
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision

        options = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(self.model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
        )
        faces: list[Face | None] = []
        with vision.FaceLandmarker.create_from_options(options) as landmarker:
            for index, frame in enumerate(frames):
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                found = landmarker.detect_for_video(image, int(index * 1000 / fps)).face_landmarks
                if not found:
                    faces.append(None)
                    continue
                height, width = frame.shape[:2]
                points = np.array([(p.x * width, p.y * height) for p in found[0]])
                faces.append(face_from_landmarks(points))
        return smooth(faces)


def smooth(faces: list[Face | None], radius: int = 2) -> list[Face | None]:
    """Average each face with its neighbours, so that the crop doesn't shake."""
    result: list[Face | None] = []
    for index, face in enumerate(faces):
        if face is None:
            result.append(None)
            continue
        near = [face]
        for step in (-1, 1):
            for distance in range(1, radius + 1):
                other = index + step * distance
                # Stop at a gap: the face on the other side may be somewhere else.
                if not 0 <= other < len(faces) or faces[other] is None:
                    break
                near.append(faces[other])
        result.append(
            Face(
                np.mean([f.box for f in near], axis=0),
                np.mean([f.oval for f in near], axis=0),
            )
        )
    return result


def crop_box(face: Face, height: int, width: int, margin: float = 0.04) -> tuple[int, ...] | None:
    """Whole-pixel crop inside the frame, with some room below the chin for an open mouth."""
    x1, y1, x2, y2 = face.box
    y2 += (y2 - y1) * margin
    x1, y1 = max(0, round(x1)), max(0, round(y1))
    x2, y2 = min(width, round(x2)), min(height, round(y2))
    if x2 - x1 < 32 or y2 - y1 < 32:
        return None
    return x1, y1, x2, y2


def mouth_mask(face: Face, box: tuple[int, ...]) -> np.ndarray:
    """Soft mask over the lower face, from 0 to 1, in crop coordinates."""
    x1, y1, x2, y2 = box
    height, width = y2 - y1, x2 - x1
    centre = (face.box[1] + face.box[3]) / 2 - y1
    oval = face.oval - [x1, y1]
    lower = oval[oval[:, 1] > centre]
    # Follow the jaw down when the new mouth opens wider than the original.
    drop = lower + [0, height * 0.03]
    mask = np.zeros((height, width), np.uint8)
    cv2.fillConvexPoly(mask, cv2.convexHull(np.concatenate([lower, drop]).astype(np.int32)), 255)

    # Keep clear of the crop's edges, so that the blur fades out inside it.
    edge = max(2, round(width * 0.04))
    mask[: round(centre) + edge] = 0
    mask[:, :edge] = mask[:, -edge:] = 0
    mask[-max(1, edge // 2) :] = 0
    size = edge * 2 + 1
    soft = cv2.GaussianBlur(mask, (size, size), 0).astype(np.float32) / 255
    ramp = np.minimum(np.arange(height)[::-1] / edge, 1.0)[:, None]
    return soft * ramp.astype(np.float32)


def blend(frame: np.ndarray, patch: np.ndarray, face: Face, box: tuple[int, ...]) -> np.ndarray:
    """Paste the generated face crop into the frame."""
    x1, y1, x2, y2 = box
    patch = cv2.resize(patch, (x2 - x1, y2 - y1), interpolation=cv2.INTER_LANCZOS4)
    mask = mouth_mask(face, box)[..., None]
    result = frame.copy()
    area = result[y1:y2, x1:x2]
    area[:] = np.round(patch * mask + area * (1 - mask)).astype(np.uint8)
    return result
