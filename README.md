# MotionTracker

MotionTracker is an interactive desktop application for AI-assisted motion tracking.

It combines Meta AI CoTracker with manual editing tools to generate high-quality animation data that can be exported as Blender armatures.

The application is designed for:

- Humans
- Quadrupeds
- Animals
- Custom skeletons

---

# Features

✅ Interactive point creation

✅ Skeleton creation

✅ CoTracker AI tracking

✅ Manual point correction

✅ Interactive graph visualization

✅ Point naming

✅ Skeleton visualization

✅ Blender armature export

✅ Quadruped compatible

---

# Workflow

Import Video

↓

Create Tracking Points

↓

Create Skeleton Connections

↓

Run AI Tracking

↓

Manual Corrections

↓

Smooth Animation

↓

Export Blender Armature

---

# Screenshots

## Main Interface

![Main Interface](screenshots/interface.png)

Interactive point creation, skeleton editing and tracking controls.

---

## AI Tracking

![Tracking](screenshots/tracking.png)

CoTracker automatically tracks all user-defined points throughout the video.

---

## Graph Editor

![Graph](screenshots/graph.png)

Interactive visualization of point trajectories over time.

---

## Blender Armature Generation

![Blender Armature](screenshots/blender_armature.png)

Automatically generated Blender armature from tracked motion. The exported rig preserves the user-defined skeleton hierarchy and is ready for animation, retargeting and further editing.

# Installation

Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/MotionTracker.git
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run

```bash
python main.py
```

---

# Requirements

Python 3.11+

Windows 10 / 11

CUDA (optional)

# Project Structure

```
MotionTracker/

checkpoints/
managers/
examples/
exports/
handlers/
screenshots/
tracking/
ui/
utils/

main.py
requirements.txt
README.md
```

---

# License

MIT License

---

# Author

Developed by Amira BEN MABROUK