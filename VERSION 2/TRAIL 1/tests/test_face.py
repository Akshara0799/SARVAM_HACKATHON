import numpy as np
import pytest

from lipdub.face import Face, blend, crop_box, face_from_landmarks, mouth_mask, smooth
from lipdub.quality import speech_match


def make_face(x=0.0):
    points = np.zeros((478, 2))
    angles = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    from lipdub.face import FACE_OVAL, NASION, NOSE_TIP

    points[FACE_OVAL] = np.stack([200 + x + 80 * np.sin(angles), 200 - 100 * np.cos(angles)], 1)
    points[NASION], points[NOSE_TIP] = (200 + x, 170), (200 + x, 215)
    return face_from_landmarks(points)


def test_box_is_centred_on_the_nose_and_ends_at_the_chin():
    assert np.allclose(make_face().box, [120, 100, 280, 300])


def test_blend_changes_only_the_lower_face():
    face = make_face()
    frame = np.full((400, 400, 3), 50, np.uint8)
    box = crop_box(face, 400, 400)
    result = blend(frame, np.full((256, 256, 3), 200, np.uint8), face, box)
    changed = (result != frame).any(axis=2)
    assert not changed[:200].any()
    assert not changed[box[3] :].any() and not changed[:, : box[0]].any()
    assert result[250, 200, 0] == 200
    assert (frame == 50).all()


def test_mask_fades_at_every_edge():
    face = make_face()
    mask = mouth_mask(face, crop_box(face, 400, 400))
    assert mask[-1].max() < 0.05
    assert mask[:, 0].max() < 0.05 and mask[:, -1].max() < 0.05


def test_faces_that_leave_the_frame():
    face = make_face()
    assert crop_box(Face(face.box - 1000, face.oval), 400, 400) is None
    x1, y1, x2, y2 = crop_box(Face(face.box + 150, face.oval + 150), 400, 400)
    assert (x2, y2) == (400, 400)
    frame = np.zeros((400, 400, 3), np.uint8)
    moved = Face(face.box + 90, face.oval + 90)
    blend(frame, np.zeros((256, 256, 3), np.uint8), moved, crop_box(moved, 400, 400))


def test_smoothing_does_not_cross_a_gap():
    faces = smooth([make_face(0), make_face(10), None, make_face(500)])
    assert faces[2] is None
    assert faces[0].box[0] == 125
    assert faces[3].box[0] == 620


def test_speech_match_ignores_punctuation_but_keeps_vowel_signs():
    assert speech_match("नमस्ते, दुनिया!", "नमस्ते दुनिया") == 1.0
    assert speech_match("की", "कु") < 1.0
    assert speech_match("नमस्ते", "") == 0.0


def test_a_face_must_be_visible_in_half_the_frames():
    from lipdub.lipsync import LipSyncError, require_face

    require_face(["face", None])
    for faces in ([], [None, None, "face"]):
        with pytest.raises(LipSyncError):
            require_face(faces)
