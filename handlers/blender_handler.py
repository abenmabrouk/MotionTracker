import os
import json
import numpy as np
from PySide6.QtWidgets import QFileDialog


class BlenderHandler:

    def __init__(self, main_window: "MainWindow"):
        self.main = main_window

    @staticmethod
    def build_blender_import_script():

        return r'''

    import bpy
    import json
    import os

    # =====================

    # Loading JSON

    # =====================

    script_dir = os.path.dirname(bpy.data.filepath)

    json_path = os.path.join(script_dir, "tracking_data.json")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    tracks = data["tracks"]
    connections = data["connections"]

    SCALE = 0.0032774

    # =====================

    # Centre du personnage

    # =====================

    frame0 = tracks[0]

    center_x = sum(p[0] for p in frame0) / len(frame0)

    center_y = sum(p[1] for p in frame0) / len(frame0)

    # =====================

    # Suppression anciens objets

    # =====================

    for obj in list(bpy.data.objects):
        if obj.type == "ARMATURE":
            bpy.data.objects.remove(obj, do_unlink=True)

        elif obj.name.startswith("P"):
            bpy.data.objects.remove(obj, do_unlink=True)

    # =====================

    # Création empties

    # =====================

    nb_points = len(tracks[0])

    empties = []

    for i in range(nb_points):
        bpy.ops.object.empty_add()
        empty = bpy.context.object
        empty.name = f"P{i}"
        empties.append(empty)

    # =====================

    # Animation des empties

    # =====================

    for frame_id, frame_points in enumerate(tracks):
        bpy.context.scene.frame_set(frame_id + 1)

        for point_id, point in enumerate(frame_points):

            x = point[0] - center_x
            y = point[1] - center_y

            empties[point_id].location = (x * SCALE, 0.2, -y * SCALE)

            empties[point_id].keyframe_insert(data_path="location")

    # =====================

    # Création armature

    # =====================

    bpy.ops.object.armature_add()

    armature = bpy.context.object
    armature.name = "TrackedArmature"

    bpy.ops.object.mode_set(mode="EDIT")

    edit_bones = armature.data.edit_bones

    edit_bones.remove(edit_bones[0])

    for p1, p2 in connections:
        bone = edit_bones.new(f"Bone_{p1}_{p2}")

        x1, y1 = frame0[p1]
        x2, y2 = frame0[p2]

        x1 -= center_x
        y1 -= center_y

        x2 -= center_x
        y2 -= center_y

        bone.head = (x1 * SCALE,0.2,-y1 * SCALE)

        bone.tail = (x2 * SCALE, 0.2, -y2 * SCALE)


    bpy.ops.object.mode_set(mode="OBJECT")

    # =====================

    # Contraintes

    # =====================

    bpy.context.view_layer.objects.active = armature

    bpy.ops.object.mode_set(mode="POSE")

    for p1, p2 in connections:
        bone_name = f"Bone_{p1}_{p2}"

        pose_bone = armature.pose.bones[bone_name]

        head_empty = empties[p1]
        tail_empty = empties[p2]

        copy_loc = pose_bone.constraints.new("COPY_LOCATION")
        copy_loc.target = head_empty

        stretch = pose_bone.constraints.new("STRETCH_TO")

        stretch.target = tail_empty


    # =====================

    # Timeline

    # =====================

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = len(tracks)

    print("Import terminé")

        '''

    def generate_blender_script(self):

        if self.main.tracks is None:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self.main,
            "Save Blender Script",
            "blender_armature.py",
            "Python (*.py)"
        )

        if not file_path:
            return

        connections = (
            self.main.skeleton_manager.get_connections()
        )

        script = self.build_blender_script(
            connections
        )

        with open(
                file_path,
                "w",
                encoding="utf-8"
        ) as f:

            f.write(script)

        self.main.log(
            "Blender script generated:"
        )

        print(file_path)

    @staticmethod
    def build_blender_script(connections):

        return f'''
        import bpy
        import csv

        CSV_PATH = r"tracking_results.csv"

        SCALE = 0.01

        connections = {connections}

        # ==========================
        # Lecture CSV
        # ==========================

        with open(CSV_PATH) as f:

            reader = csv.DictReader(f)

            rows = list(reader)

        # ==========================
        # Détection points
        # ==========================

        point_names = []

        for key in rows[0].keys():

            if key.endswith("_X"):

                point_names.append(
                    key.replace("_X", "")
                )

        # ==========================
        # Création empties
        # ==========================

        empties = {{}}

        for point_name in point_names:

            bpy.ops.object.empty_add()

            obj = bpy.context.object

            obj.name = point_name

            empties[point_name] = obj

        # ==========================
        # Animation
        # ==========================

        for row in rows:

            frame = int(
                row["Frame"]
            ) + 1

            bpy.context.scene.frame_set(
                frame
            )

            for point_name in point_names:

                x = float(
                    row[f"{{point_name}}_X"]
                )

                y = float(
                    row[f"{{point_name}}_Y"]
                )

                obj = empties[
                    point_name
                ]

                obj.location = (
                    x * SCALE,
                    y * SCALE,
                    0
                )

                obj.keyframe_insert(
                    data_path="location"
                )

        # ==========================
        # Armature
        # ==========================

        bpy.ops.object.armature_add()

        armature = bpy.context.object

        armature.name = "TrackedArmature"

        bpy.ops.object.mode_set(
            mode='EDIT'
        )

        edit_bones = (
            armature.data.edit_bones
        )

        edit_bones.remove(
            edit_bones[0]
        )

        first_row = rows[0]

        for p1, p2 in connections:

            bone = edit_bones.new(
                f"Bone_{{p1}}_{{p2}}"
            )

            x1 = float(
                first_row[
                    f"P{{p1}}_X"
                ]
            )

            y1 = float(
                first_row[
                    f"P{{p1}}_Y"
                ]
            )

            x2 = float(
                first_row[
                    f"P{{p2}}_X"
                ]
            )

            y2 = float(
                first_row[
                    f"P{{p2}}_Y"
                ]
            )

            bone.head = (
                x1 * SCALE,
                y1 * SCALE,
                0
            )

            bone.tail = (
                x2 * SCALE,
                y2 * SCALE,
                0
            )

        bpy.ops.object.mode_set(
            mode='OBJECT'
        )

        print(
            "Armature created"
        )
        '''

    def generate_blender_package(self):

        if self.main.tracks is None:
            return

        folder = QFileDialog.getExistingDirectory(
            self.main,
            "Select Blender Export Folder"
        )

        if not folder:
            return

        data = {
            "tracks": self.convert_numpy(
                self.main.tracks
            ),
            "connections": self.convert_numpy(
                self.main.skeleton_manager.get_connections()
            )
        }

        json_path = os.path.join(
            folder,
            "tracking_data.json"
        )

        with open(
                json_path,
                "w",
                encoding="utf-8"
        ) as f:

            json.dump(
                data,
                f,
                indent=4
            )

        script_path = os.path.join(
            folder,
            "blender_import.py"
        )

        with open(
                script_path,
                "w",
                encoding="utf-8"
        ) as f:

            f.write(
                self.build_blender_import_script()
            )

        self.main.log(
            "Blender Package created"
        )

        print(json_path)
        print(script_path)

    def convert_numpy(self, obj):

        if isinstance(obj, np.ndarray):
            return obj.tolist()

        if isinstance(obj, np.generic):
            return obj.item()

        if isinstance(obj, list):
            return [
                self.convert_numpy(x)
                for x in obj
            ]

        if isinstance(obj, tuple):
            return [
                self.convert_numpy(x)
                for x in obj
            ]

        if isinstance(obj, dict):
            return {
                k: self.convert_numpy(v)
                for k, v in obj.items()
            }

        return obj
