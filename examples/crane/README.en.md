# Crane at Sunrise

[简体中文](README.md) · **English** · [Installation](../../README.en.md#start)

[▶ Watch the film](https://andyhuo520.github.io/ink-in-motion/?lang=en#crane) · [Download the original pack](https://github.com/andyhuo520/ink-in-motion/releases/latest/download/crane-manual.zip) · [Install Renoise MCP](https://renoise.ai/mcp?utm_source=berryxia&utm_medium=skill&utm_campaign=ink-in-motion)

A red-crowned crane carries a drop of vermilion back to a sheet of xuan paper. To check the ending, look for three beats. The beak touches the sheet, lifts away and leaves a mark that grows into the sun.

The five supplied frames are 1280 × 720. Match the bird’s heading and the phase of its wingbeat as it crosses from one material to another.

## Keyframes

Select a still to open the full image. The numbered links below it open the original image prompts. The English shot prompts below are adapted from the Chinese production notes.

| [![K0](k0.jpg)](k0.jpg) | [![K1](k1.jpg)](k1.jpg) | [![K2](k2.jpg)](k2.jpg) | [![K3](k3.jpg)](k3.jpg) | [![K4](k4.jpg)](k4.jpg) |
|:---:|:---:|:---:|:---:|:---:|
| [K0](k0.txt) | [K1](k1.txt) | [K2](k2.txt) | [K3](k3.txt) | [K4](k4.txt) |

## Shot list

Use 16:9 frames and check the price before generating. The standard setting is HappyWan at 720p. If your service accepts only a starting image, carry the last clear frame into the next shot.

| Seconds | English prompt | Start | End | Original |
|---|---|---|---|---|
| 0–12 | [V0](#v0) | K0 | K1 | [中文](v0.txt) |
| 12–22 | [V1](#v1) | K1 | K2 | [中文](v1.txt) |
| 22–33 | [V2](#v2) | K2 | K3 | [中文](v2.txt) |
| 33–45 | [V3](#v3) | K3 | K4 | [中文](v3.txt) |

### V0

```text
One continuous 12-second macro shot, 16:9. Use physical materials, natural motion and shifting focus. Keep one subject throughout. Record only the sounds of the action. No speech, music, text, logos or dissolves.

Track a single red-crowned crane to the right in angled morning light. During the first three seconds a brush dots vermilion on its crown and lifts away. Ink feathers rise from fibrous paper. The bird opens its eyes and pushes off. Follow a black flight feather over the paper edge and into the miniature landscape of a blue-and-white porcelain dish. Its wingtip turns to painted porcelain, then the body follows. The red crown stays clear. Let one wing chime against the glaze. In the last five seconds skim over the rim onto deep green silk. From the contact point, porcelain feathers become white Suzhou embroidery above gold pine branches.
```

### V1

```text
One continuous 10-second macro shot, 16:9. Use physical materials, natural motion and shifting focus. Keep one subject throughout. Record only the sounds of the action. No speech, music, text, logos or dissolves.

Follow the same crane with its long black neck extended, legs together behind it, red crown and straight beak. For three seconds the wingbeats ripple green silk above gold pine needles. A wingtip lifts a gold thread and pulls it taut. Black lacquer fan ribs open one by one from left to right. Track along the folds from stitched silk to glossy lacquer. Feather tips grazing each fold acquire gold leaf from tip to root. Rise with the wings over gilded cloud patterns, catching the moving window reflection. Hear the thread tighten, the ribs click and the air move.
```

### V2

```text
One continuous 11-second macro shot, 16:9. Use physical materials, natural motion and shifting focus. Keep one subject throughout. Record only the sounds of the action. No speech, music, text, logos or dissolves.

Follow one gilded crane over a black folding fan. Dive close to one feather as the ribs pass in front of the camera. The breeze opens a silk landscape scroll. Over the next four seconds, follow the crane off the closing fan into miniature blue-green mountains. The gold feathers return to white from the tips inward. Skim pine trees, a stone bridge and rippling water. The bird spots one bead of vermilion in the river. It slows, extends its legs and touches down, making two rings on the water. It lowers its neck until its beak just touches the bead.
```

### V3

```text
One continuous 12-second macro shot, 16:9. Use physical materials, natural motion and shifting focus. Keep one subject throughout. Record only the sounds of the action. No speech, music, text, logos or dissolves.

Follow the single white crane lifting a vermilion drop in its beak. It pushes off the water and flies over the scroll edge toward blank sky above distant ink mountains on xuan paper. From seconds three to six, move alongside at paper level. The beak touches the paper, deposits the drop and lifts away. The red dot stays behind. Over the next three seconds it spreads into one round rising sun. Wing feathers return to ink strokes as the crane rises. Pull back to reveal the crane, sun and pine. For the final three seconds keep the sun still, the right side clear and the paper gently lit.
```

## Final edit

Place a soft drop sound at the moment the vermilion touches the paper. Once the sun is complete, write **鹤舞朝阳** vertically on the right. Omit the seal and signature.

To build another prompt pack, edit a copy of [plan.json](plan.json) and run the following from the repository root. Copy your stills separately. The supplied plan contains the original Chinese video prompts.

```sh
python3 skills/ink-in-motion/scripts/manual.py examples/crane/plan.json my-film
```

Check the direction of motion and sound at each join. Remove repeated boundary frames. Export 45 seconds at 24 fps as H.264 MP4 with AAC audio.
