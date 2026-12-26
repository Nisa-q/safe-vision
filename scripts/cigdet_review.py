"""Private Colab-only bounded image viewer and separate immutable review events."""

from __future__ import annotations

import importlib
import io
import uuid
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from scripts.canonical_data import digest, encoded
from scripts.cigdet_audit import no_links, review_sample, write_private
from scripts.ingestion import require


def preview(payload: Path, row: dict[str, Any], show_boxes: bool = True) -> bytes:
    target = payload / row["image_ref"]
    no_links(target)
    require(target.resolve().is_relative_to(payload.resolve()), "Invalid preview reference.")
    require(target.stat().st_size <= 16 * 1024 * 1024, "Preview budget exceeded.")
    content = target.read_bytes()
    require(
        digest(content) == row["image_sha256"] and not row["corrupt"], "Preview integrity failed."
    )
    with Image.open(io.BytesIO(content)) as image:
        require(image.width * image.height <= 20_000_000, "Preview pixel budget exceeded.")
        canvas = image.convert("RGB")
    canvas.thumbnail((2048, 2048))
    sx, sy = canvas.width / row["width"], canvas.height / row["height"]
    if show_boxes:
        draw = ImageDraw.Draw(canvas)
        for x, y, w, h in row["boxes"]:
            draw.rectangle((x * sx, y * sy, (x + w) * sx, (y + h) * sy), outline="red", width=2)
    output = io.BytesIO()
    canvas.save(output, format="PNG")
    return output.getvalue()


def record_review(directory: Path, row: dict[str, Any], verdict: str, audit_sha256: str) -> Path:
    require(verdict in {"correct", "incorrect", "suspicious"}, "Invalid manual verdict.")
    event = {
        "schema_version": 1,
        "dataset": "cigdet-v1",
        "sample_id": row["sample_id"],
        "image_sha256": row["image_sha256"],
        "audit_sha256": audit_sha256,
        "verdict": verdict,
        "training_ready": False,
    }
    path = directory / ("review-" + uuid.uuid4().hex + ".json")
    write_private(path, event)
    return path


def show_viewer(payload: Path, audit: dict[str, Any], review_directory: Path) -> Any:
    widgets: Any = importlib.import_module("ipywidgets")
    display: Any = importlib.import_module("IPython.display")
    initial = set(review_sample(audit))
    by_id = {r["sample_id"]: r for r in audit["rows"]}
    audit_hash = digest(encoded(audit))
    split = widgets.Dropdown(
        options=["all", "train", "test", "valid", "validation", "unknown"], description="Split"
    )
    category = widgets.Dropdown(
        options=["all", "small", "negative_candidate", "suspect", "duplicate"], description="Filter"
    )
    first30 = widgets.Checkbox(value=True, description="Initial diverse30")
    boxes = widgets.Checkbox(value=True, description="Bounding boxes")
    zoom = widgets.FloatSlider(value=1, min=0.5, max=4, step=0.25, description="Zoom")
    previous, following = widgets.Button(description="Previous"), widgets.Button(description="Next")
    verdict = widgets.Dropdown(
        options=["correct", "incorrect", "suspicious"], description="Verdict"
    )
    save = widgets.Button(description="Save separate review")
    image = widgets.Image(format="png")
    info, status = widgets.Label(), widgets.Label()
    state: dict[str, Any] = {"ids": [], "index": 0}
    duplicate_ids = {sid for members in audit["duplicate_groups"] for sid in members}

    def refresh(change: Any = None) -> None:
        ids: list[str] = []
        for sid, row in by_id.items():
            if first30.value and sid not in initial:
                continue
            if split.value != "all" and row["split"] != split.value:
                continue
            tag = category.value
            if tag == "small" and not row["small_boxes"]:
                continue
            if tag == "negative_candidate" and row["kind"] != tag:
                continue
            if tag == "duplicate" and sid not in duplicate_ids:
                continue
            if tag == "suspect" and not (
                row["corrupt"] or row["label_state"] in {"missing", "invalid", "ambiguous"}
            ):
                continue
            ids.append(sid)
        state["ids"] = ids
        state["index"] = min(state["index"], max(0, len(ids) - 1))
        if not ids:
            image.value = b""
            info.value = "No matching samples."
            return
        row = by_id[ids[state["index"]]]
        try:
            image.value = preview(payload, row, boxes.value)
            image.layout.width = str(int(min(row["width"], 2048) * zoom.value)) + "px"
        except (OSError, ValueError):
            image.value = b""
            status.value = "Preview rejected; inspect corrupt/integrity flags."
        info.value = (
            f"{state['index'] + 1}/{len(ids)} | {row['sample_id']} | "
            f"{row['width']}x{row['height']} | {row['label_state']} | "
            f"boxes={len(row['boxes'])} invalid={row['invalid_boxes']} | {row['kind']} | "
            f"class0 mapping={audit['summary']['class_mapping_status']}"
        )

    def move(step: int) -> None:
        if state["ids"]:
            state["index"] = (state["index"] + step) % len(state["ids"])
        refresh()

    def save_event(button: Any) -> None:
        if state["ids"]:
            try:
                record_review(
                    review_directory, by_id[state["ids"][state["index"]]], verdict.value, audit_hash
                )
                status.value = "Private review event saved; original annotation unchanged."
            except (OSError, ValueError):
                status.value = "Review save failed; no raw diagnostics displayed."

    def go_previous(button: Any) -> None:
        move(-1)

    def go_next(button: Any) -> None:
        move(1)

    previous.on_click(go_previous)
    following.on_click(go_next)
    save.on_click(save_event)
    for control in (split, category, first30, boxes, zoom):
        control.observe(refresh, names="value")
    container = widgets.VBox(
        [
            widgets.HBox([split, category]),
            widgets.HBox([first30, boxes, zoom]),
            widgets.HBox([previous, following]),
            info,
            widgets.Box([image], layout=widgets.Layout(overflow="auto", height="650px")),
            widgets.HBox([verdict, save]),
            status,
        ]
    )
    refresh()
    display.display(container)
    return container
