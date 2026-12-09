# -*- coding: utf-8 -*-
"""ИМРУВ — сборка, сборочные ограничения и кинематика в Siemens NX (NX Open)."""

import os

# ВАЖНО: в NX Open Python подмодули НЕ загружаются автоматически вместе
# с "import NXOpen" — каждый нужно импортировать явно, иначе обращение
# вида NXOpen.Features.Block.Null даёт:
#   AttributeError: module 'NXOpen' has no attribute 'Features'
import NXOpen
import NXOpen.Features           # Block, Cylinder, BlockFeatureBuilder, ...
import NXOpen.Assemblies         # ComponentAssembly, компоненты сборки
import NXOpen.Positioning        # Constraint.Type / Constraint.Alignment

try:
    import NXOpen.Motion as M    # требуется лицензия/модуль NX Motion
except Exception as _motion_err:  # noqa: BLE001
    M = None
    _MOTION_IMPORT_ERROR = _motion_err
else:
    _MOTION_IMPORT_ERROR = None


# =====================================================================
#  КОНФИГУРАЦИЯ
# =====================================================================

WORK_DIR = r"C:\IMRUV_NX"

PARTS_DIR = os.path.join(WORK_DIR, "parts")
ASM_NAME = "IMRUV_assembly"

BUILD_PARTS = True
BUILD_ASSEMBLY = True
BUILD_CONSTRAINTS = True       # сборочные ограничения
BUILD_MOTION = True            # Simulation (NX Motion)
RUN_ANIMATION = False          # True — драйверы + решение SOL_IMRUV

PITCH_LIMIT_DEG = 20.0
ROLL_LIMIT_DEG = 20.0
PLUNGER_STROKE = 18.0

SPRING_STIFFNESS = 6.83        # Н/мм
SPRING_FREE_LENGTH = 80.0      # мм
SPRING_CNTR_FREE = 32.0        # мм

# =====================================================================
#  ГЕОМЕТРИЯ (мм)
#  X — вправо, Y — вперёд, Z — вверх. Начало — центр опорной плоскости.
# =====================================================================
#
#  Тело: ("block", (x,y,z), L, W, H, link) или
#        ("cyl", (x,y,z), (dx,dy,dz), D, H, link)
#
#  Каждая деталь содержит тела только одного звена — это позволяет
#  накладывать сборочные ограничения на отдельные кольца подшипников.
#
PART_SPECS = [
    {
        # Поз. 3 — основание, на нём крепятся два подшипника 127
        "name": "P00_Base_3",
        "bodies": [
            ("block", (-75.0, -65.0, 0.0), 150.0, 130.0, 12.0, "BASE"),
            ("block", (-65.0, -15.0, 12.0), 20.0, 30.0, 60.0, "BASE"),
            ("block", (45.0, -15.0, 12.0), 20.0, 30.0, 60.0, "BASE"),
            ("block", (-50.0, -50.0, 12.0), 100.0, 100.0, 8.0, "BASE"),
            # Направляющая втулка плунжера (центр, ось Z)
            ("cyl", (0.0, 0.0, 12.0), (0.0, 0.0, 1.0), 16.0, 10.0, "BASE"),
        ],
    },
    {
        # Поз. 127, левый подшипник — наружное кольцо
        "name": "P01_Bearing_127_L_Outer",
        "bodies": [
            ("cyl", (-51.0, 0.0, 60.0), (1.0, 0.0, 0.0), 32.0, 12.0, "BASE"),
        ],
    },
    {
        # Поз. 127, левый подшипник — внутреннее кольцо
        "name": "P02_Bearing_127_L_Inner",
        "bodies": [
            ("cyl", (-53.0, 0.0, 60.0), (1.0, 0.0, 0.0), 15.0, 16.0, "FRAME87"),
        ],
    },
    {
        # Поз. 127, правый подшипник — наружное кольцо
        "name": "P03_Bearing_127_R_Outer",
        "bodies": [
            ("cyl", (39.0, 0.0, 60.0), (1.0, 0.0, 0.0), 32.0, 12.0, "BASE"),
        ],
    },
    {
        # Поз. 127, правый подшипник — внутреннее кольцо
        "name": "P04_Bearing_127_R_Inner",
        "bodies": [
            ("cyl", (37.0, 0.0, 60.0), (1.0, 0.0, 0.0), 15.0, 16.0, "FRAME87"),
        ],
    },
    {
        # Вал внутри подшипников 127, идёт к рамке 87
        "name": "P05_HandleShaft",
        "bodies": [
            ("cyl", (-60.0, 0.0, 60.0), (1.0, 0.0, 0.0), 15.0, 120.0, "FRAME87"),
        ],
    },
    {
        # Поз. 87 — внешняя рамка кардана
        "name": "P06_Frame_87",
        "bodies": [
            ("block", (-40.0, -45.0, 60.0), 10.0, 90.0, 50.0, "FRAME87"),
            ("block", (30.0, -45.0, 60.0), 10.0, 90.0, 50.0, "FRAME87"),
            ("block", (-30.0, -10.0, 95.0), 60.0, 20.0, 20.0, "FRAME87"),
        ],
    },
    {
        # Поз. 115 — подшипник на рамке 87, наружное кольцо
        "name": "P07_Bearing_115_Outer",
        "bodies": [
            ("cyl", (0.0, -6.0, 105.0), (0.0, 1.0, 0.0), 32.0, 12.0, "FRAME87"),
        ],
    },
    {
        # Поз. 115 — внутреннее кольцо
        "name": "P08_Bearing_115_Inner",
        "bodies": [
            ("cyl", (0.0, -8.0, 105.0), (0.0, 1.0, 0.0), 15.0, 16.0, "FRAME105"),
        ],
    },
    {
        # Внутренний вал через подшипник 115 к деталям 105 и 79
        "name": "P09_InnerShaft",
        "bodies": [
            ("cyl", (0.0, -50.0, 105.0), (0.0, 1.0, 0.0), 15.0, 100.0, "FRAME105"),
        ],
    },
    {
        # Поз. 105 — внутренняя рамка (ступица)
        "name": "P10_Hub_105",
        "bodies": [
            ("block", (-20.0, -15.0, 85.0), 40.0, 30.0, 40.0, "FRAME105"),
        ],
    },
    {
        # Поз. 79 — плита, нагружающая пружины
        "name": "P11_Plate_79",
        "bodies": [
            ("cyl", (0.0, 0.0, 94.0), (0.0, 0.0, 1.0), 84.0, 12.0, "FRAME105"),
        ],
    },
    {
        # Вал рукоятки + рукоятка + верх
        "name": "P12_Grip",
        "bodies": [
            ("cyl", (0.0, 0.0, 105.0), (0.0, 0.0, 1.0), 20.0, 125.0, "FRAME105"),
            ("cyl", (0.0, 0.0, 160.0), (0.0, 0.0, 1.0), 36.0, 90.0, "FRAME105"),
            ("cyl", (0.0, 0.0, 250.0), (0.0, 0.0, 1.0), 28.0, 15.0, "FRAME105"),
        ],
    },
    {
        # Плунжер
        "name": "P13_Plunger",
        "bodies": [
            ("cyl", (0.0, 0.0, 50.0), (0.0, 0.0, 1.0), 12.0, 38.0, "PLUNGER"),
            ("cyl", (0.0, 0.0, 88.0), (0.0, 0.0, 1.0), 56.0, 6.0, "PLUNGER"),
        ],
    },
]

LINK_TAGS = ["BASE", "FRAME87", "FRAME105", "PLUNGER"]
LINK_NAMES = {
    "BASE": "L_BASE",
    "FRAME87": "L_FRAME_87",
    "FRAME105": "L_FRAME_105",
    "PLUNGER": "L_PLUNGER",
}

# Жёсткие группы для сборочных ограничений (Bond)
BOND_GROUPS = [
    ["P01_Bearing_127_L_Outer", "P03_Bearing_127_R_Outer"],
    ["P02_Bearing_127_L_Inner", "P04_Bearing_127_R_Inner",
     "P05_HandleShaft", "P06_Frame_87", "P07_Bearing_115_Outer"],
    ["P08_Bearing_115_Inner", "P09_InnerShaft",
     "P10_Hub_105", "P11_Plate_79", "P12_Grip"],
]


# =====================================================================
#  ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# =====================================================================

def set_expr(part, expr, value):
    """Безопасная запись выражения NXOpen.Expression."""
    text = str(value)
    try:
        expr.RightHandSide = text
        return
    except Exception:
        pass
    try:
        part.Expressions.Edit(expr, text)
    except Exception:
        pass


def _set(obj, name, value):
    """Установить свойство, если оно существует."""
    try:
        setattr(obj, name, value)
        return True
    except Exception:
        return False


class ImruvNxBuilder(object):
    """Построение деталей, сборки, ограничений и кинематики ИМРУВ."""

    def __init__(self):
        self.session = NXOpen.Session.GetSession()
        self.parts = {}
        self.part_bodies = {}
        self.components = {}
        self.comp_parts = {}
        self.links = {}
        self.joints = {}
        self.springs = {}
        self.sim_part = None
        self.asm = None

    # -----------------------------------------------------------------
    def log(self, text):
        print(text)
        try:
            lw = self.session.ListingWindow
            lw.Open()
            lw.WriteLine(text)
        except Exception:
            pass

    # -----------------------------------------------------------------
    #  Примитивы
    # -----------------------------------------------------------------
    def add_block(self, part, origin, length, width, height):
        builder = part.Features.CreateBlockFeatureBuilder(NXOpen.Features.Block.Null)
        builder.Type = NXOpen.Features.BlockFeatureBuilder.Types.OriginAndEdgeLengths
        try:
            builder.SetOriginAndLengths(
                NXOpen.Point3d(origin[0], origin[1], origin[2]),
                str(length), str(width), str(height),
            )
        except Exception:
            set_expr(part, builder.Length, length)
            set_expr(part, builder.Width, width)
            set_expr(part, builder.Height, height)
            builder.Origin = NXOpen.Point3d(origin[0], origin[1], origin[2])
        feature = builder.CommitFeature()
        builder.Destroy()
        return feature

    def add_cylinder(self, part, origin, direction, diameter, height):
        builder = part.Features.CreateCylinderBuilder(NXOpen.Features.Cylinder.Null)
        builder.Type = NXOpen.Features.CylinderBuilder.Types.AxisDiameterAndHeight
        builder.Origin = NXOpen.Point3d(origin[0], origin[1], origin[2])
        builder.Direction = NXOpen.Vector3d(direction[0], direction[1], direction[2])
        set_expr(part, builder.Diameter, diameter)
        set_expr(part, builder.Height, height)
        try:
            axis = part.Axes.CreateAxis(
                NXOpen.Point3d(origin[0], origin[1], origin[2]),
                NXOpen.Vector3d(direction[0], direction[1], direction[2]),
                NXOpen.SmartObject.UpdateOption.WithinModeling,
            )
            builder.Axis = axis
        except Exception:
            pass
        feature = builder.CommitFeature()
        builder.Destroy()
        return feature

    def feature_bodies(self, part, feature):
        bodies = []
        try:
            bodies = list(feature.GetBodies())
        except Exception:
            pass
        if not bodies:
            try:
                bodies = list(part.Bodies)
            except Exception:
                bodies = []
        return bodies

    # -----------------------------------------------------------------
    #  Детали
    # -----------------------------------------------------------------
    def build_parts(self):
        if not os.path.isdir(PARTS_DIR):
            os.makedirs(PARTS_DIR)

        for spec in PART_SPECS:
            name = spec["name"]
            self.log("  Деталь %s ..." % name)
            part = self.session.Parts.NewDisplay(name, NXOpen.Part.Units.Millimeters)
            bodies = []
            for body_spec in spec["bodies"]:
                kind = body_spec[0]
                if kind == "block":
                    _, origin, length, width, height, link = body_spec
                    feature = self.add_block(part, origin, length, width, height)
                elif kind == "cyl":
                    _, origin, direction, diameter, height, link = body_spec
                    feature = self.add_cylinder(part, origin, direction, diameter, height)
                else:
                    raise ValueError("Неизвестный тип тела: %s" % kind)
                for body in self.feature_bodies(part, feature):
                    bodies.append((body, link))

            path = os.path.join(PARTS_DIR, name + ".prt")
            part.SaveAs(path)
            self.parts[name] = part
            self.part_bodies[name] = bodies
            self.log("    -> %s (тел: %d)" % (path, len(bodies)))

    # -----------------------------------------------------------------
    #  Сборка
    # -----------------------------------------------------------------
    def build_assembly(self):
        self.log("Сборка %s ..." % ASM_NAME)
        asm = self.session.Parts.NewDisplay(ASM_NAME, NXOpen.Part.Units.Millimeters)
        self.asm = asm

        try:
            identity = NXOpen.Matrix3x3(1.0, 0.0, 0.0,
                                        0.0, 1.0, 0.0,
                                        0.0, 0.0, 1.0)
        except Exception:
            identity = NXOpen.Matrix3x3()
            identity.Xx = 1.0; identity.Xy = 0.0; identity.Xz = 0.0
            identity.Yx = 0.0; identity.Yy = 1.0; identity.Yz = 0.0
            identity.Zx = 0.0; identity.Zy = 0.0; identity.Zz = 1.0

        for spec in PART_SPECS:
            name = spec["name"]
            path = os.path.join(PARTS_DIR, name + ".prt")
            comp, status = asm.ComponentAssembly.AddComponent(
                path, "Entire Part", name,
                NXOpen.Point3d(0.0, 0.0, 0.0), identity, 1,
            )
            self.components[name] = comp
            self.comp_parts[name] = self.parts.get(name)
            self.log("  + %s" % name)

        asm_path = os.path.join(WORK_DIR, ASM_NAME + ".prt")
        asm.SaveAs(asm_path)
        self.log("  Сохранено: %s" % asm_path)

    # -----------------------------------------------------------------
    #  Сборочные ограничения
    # -----------------------------------------------------------------
    def _comp(self, name):
        return self.components[name]

    def _occurrence_face(self, comp, face):
        """Грань в контексте сборки (для ограничения)."""
        try:
            occurrence = comp.FindOccurrence(face)
            if occurrence is not None:
                return occurrence
        except Exception:
            pass
        return face

    def _part_of(self, comp):
        """Деталь компонента (по словарю компонентов)."""
        for name, candidate in self.components.items():
            try:
                if candidate.Tag == comp.Tag:
                    return self.comp_parts.get(name)
            except Exception:
                continue
        return None

    def _first_face(self, comp):
        """Первая грань компонента (для Bond / Fix)."""
        part = self._part_of(comp)
        bodies = []
        try:
            bodies = list(part.Bodies)
        except Exception:
            pass
        if not bodies:
            try:
                bodies = list(comp.Prototype.Bodies)
            except Exception:
                bodies = []
        for body in bodies:
            try:
                faces = body.GetFaces()
                if len(faces) > 0:
                    return self._occurrence_face(comp, faces[0])
            except Exception:
                continue
        return None

    def _make_constraint(self, ctype, name, refs, persistent=True):
        """
        refs: список (component, geometry, uses_axis) — 1 или 2 штуки.
        Возвращает Constraint или None.
        """
        try:
            positioner = self.asm.ComponentAssembly.Positioner
        except Exception as exc:
            self.log("    ! Positioner: %s" % exc)
            return None

        try:
            constraint = positioner.CreateConstraint(persistent)
        except Exception as exc:
            self.log("    ! CreateConstraint(%s): %s" % (name, exc))
            return None

        try:
            constraint.ConstraintType = ctype
            for comp, geometry, uses_axis in refs:
                try:
                    constraint.CreateConstraintReference(comp, geometry, uses_axis, False)
                except Exception:
                    constraint.CreateConstraintReference(comp, geometry, uses_axis, False, False)
            # Выравнивание имеет смысл не для всех типов (например, Fix)
            try:
                constraint.ConstraintAlignment = NXOpen.Positioning.Constraint.Alignment.InferAlign
            except Exception:
                pass
        except Exception as exc:
            self.log("    ! %s: %s" % (name, exc))
            try:
                constraint.Destroy()
            except Exception:
                pass
            return None

        self.log("  Ограничение %s (%s)" % (name, ctype))
        return constraint

    def _fix(self, name, comp):
        face = self._first_face(comp)
        if face is None:
            self.log("    ! %s: нет грани" % name)
            return None
        return self._make_constraint(
            NXOpen.Positioning.Constraint.Type.Fix, name,
            [(comp, face, False)],
        )

    def _bond(self, name, comp_a, comp_b):
        face_a = self._first_face(comp_a)
        face_b = self._first_face(comp_b)
        if face_a is None or face_b is None:
            self.log("    ! %s: нет грани" % name)
            return None
        return self._make_constraint(
            NXOpen.Positioning.Constraint.Type.Bond, name,
            [(comp_a, face_a, False), (comp_b, face_b, False)],
        )

    def _concentric(self, name, comp_a, comp_b, axis_point, axis_dir):
        """
        Соосность двух цилиндрических граней. Ищем первую цилиндрическую
        грань у каждого компонента; если не нашли — ограничение не создаётся.
        """
        face_a = self._cylindrical_face(comp_a)
        face_b = self._cylindrical_face(comp_b)
        if face_a is None or face_b is None:
            self.log("    ! %s: нет цилиндрической грани" % name)
            return None
        return self._make_constraint(
            NXOpen.Positioning.Constraint.Type.Concentric, name,
            [(comp_a, face_a, True), (comp_b, face_b, True)],
        )

    def _cylindrical_face(self, comp):
        part = self._part_of(comp)
        bodies = []
        try:
            bodies = list(part.Bodies)
        except Exception:
            pass
        if not bodies:
            try:
                bodies = list(comp.Prototype.Bodies)
            except Exception:
                bodies = []
        for body in bodies:
            for face in body.GetFaces():
                try:
                    if face.SolidFaceType == NXOpen.Face.FaceType.Cylindrical:
                        return self._occurrence_face(comp, face)
                except Exception:
                    continue
        return None

    def build_assembly_constraints(self):
        self.log("Сборочные ограничения ...")
        base = self._comp("P00_Base_3")

        # 1. Основание закреплено
        self._fix("FIX_Base_3", base)

        # 2. Наружные кольца 127 — на основании
        for ring in ("P01_Bearing_127_L_Outer", "P03_Bearing_127_R_Outer"):
            self._bond("BOND_%s_Base" % ring, self._comp(ring), base)

        # 3. Жёсткие группы
        for group in BOND_GROUPS:
            anchor = self._comp(group[0])
            for other in group[1:]:
                self._bond("BOND_%s_%s" % (group[0], other),
                           anchor, self._comp(other))

        # 4. Соосность колец и валов.
        #    Наружное кольцо 127 (на основании) <-> вал (рамка 87):
        #    ось X, вращение вокруг неё остаётся свободным.
        #    Одного соосного ограничения достаточно: правый подшипник
        #    наследует ось через жёсткий вал.
        self._concentric("CONC_127L_Outer_Shaft",
                         self._comp("P01_Bearing_127_L_Outer"),
                         self._comp("P05_HandleShaft"),
                         (0.0, 0.0, 60.0), (1.0, 0.0, 0.0))
        #    Наружное кольцо 115 (рамка 87) <-> внутренний вал (рамка 105):
        #    ось Y, вращение вокруг неё остаётся свободным.
        self._concentric("CONC_115_Outer_Shaft",
                         self._comp("P07_Bearing_115_Outer"),
                         self._comp("P09_InnerShaft"),
                         (0.0, 0.0, 105.0), (0.0, 1.0, 0.0))
        #    Плунжер <-> направляющая втулка основания: ось Z.
        self._concentric("CONC_Plunger_Guide",
                         self._comp("P13_Plunger"),
                         base,
                         (0.0, 0.0, 50.0), (0.0, 0.0, 1.0))

        # 5. Обновить модель
        try:
            self.asm.Update()
        except Exception:
            pass

    # -----------------------------------------------------------------
    #  Motion: точки и направления
    # -----------------------------------------------------------------
    def point(self, coords):
        return self.sim_part.Points.CreatePoint(
            NXOpen.Point3d(coords[0], coords[1], coords[2])
        )

    def direction(self, origin, vector):
        return self.sim_part.Directions.CreateDirection(
            NXOpen.Point3d(origin[0], origin[1], origin[2]),
            NXOpen.Vector3d(vector[0], vector[1], vector[2]),
            NXOpen.SmartObject.UpdateOption.WithinModeling,
        )

    # -----------------------------------------------------------------
    #  Motion: звенья
    # -----------------------------------------------------------------
    def build_links(self, mm):
        for tag in LINK_TAGS:
            link_name = LINK_NAMES[tag]
            builder = mm.Links.CreateLinkBuilder(M.Link.Null)
            builder.Name = link_name

            for part_name, bodies in self.part_bodies.items():
                comp = self.components.get(part_name)
                if comp is None:
                    continue
                for body, link_tag in bodies:
                    if link_tag != tag:
                        continue
                    occurrence = None
                    try:
                        occurrence = comp.FindOccurrence(body)
                    except Exception:
                        occurrence = None
                    target = occurrence if occurrence is not None else body
                    try:
                        builder.Geometries.Add(target)
                    except Exception as exc:
                        self.log("    ! Не добавить тело в %s: %s" % (link_name, exc))

            link = builder.Commit()
            builder.Destroy()
            self.links[tag] = link
            self.log("  Звено %s" % link_name)

        try:
            self.session.MotionSession.FixLinkToGround(self.links["BASE"])
            self.log("  Основание L_BASE закреплено (FixLinkToGround)")
        except Exception as exc:
            self.log("  ! FixLinkToGround: %s" % exc)

    # -----------------------------------------------------------------
    #  Motion: шарниры
    # -----------------------------------------------------------------
    def _set_link(self, jd, prop_base, link):
        if _set(jd, prop_base, link):
            return
        try:
            getattr(jd, prop_base + "Selection").Value = link
        except Exception as exc:
            raise RuntimeError("Не удалось назначить звено %s: %s" % (prop_base, exc))

    def add_joint(self, mm, name, joint_type, link_a, link_b,
                  origin, vector, lower=None, upper=None, limit_kind="angle"):
        builder = mm.Joints.CreateJointBuilder(M.Joint.Null)
        jd = builder.JointDefine
        jd.JointType = joint_type
        self._set_link(jd, "FirstLink", link_a)
        self._set_link(jd, "SecondLink", link_b)
        jd.FirstOrigin = self.point(origin)
        jd.FirstVector = self.direction(origin, vector)
        jd.Name = name

        if lower is not None:
            try:
                jd.LowerLimitDefined = True
            except Exception:
                pass
            try:
                if limit_kind == "angle":
                    jd.LowerLimitAngleExpression.RightHandSide = str(lower)
                else:
                    jd.LowerLimitExpression.RightHandSide = str(lower)
            except Exception:
                pass
        if upper is not None:
            try:
                jd.UpperLimitDefined = True
            except Exception:
                pass
            try:
                if limit_kind == "angle":
                    jd.UpperLimitAngleExpression.RightHandSide = str(upper)
                else:
                    jd.UpperLimitExpression.RightHandSide = str(upper)
            except Exception:
                pass

        joint = builder.Commit()
        builder.Destroy()
        self.joints[name] = joint
        self.log("  Шарнир %s" % name)
        return joint

    def build_joints(self, mm):
        self.add_joint(
            mm, "J_PITCH", M.JointDefine.Type.Revolute,
            self.links["BASE"], self.links["FRAME87"],
            (0.0, 0.0, 60.0), (1.0, 0.0, 0.0),
            -PITCH_LIMIT_DEG, PITCH_LIMIT_DEG, "angle",
        )
        self.add_joint(
            mm, "J_ROLL", M.JointDefine.Type.Revolute,
            self.links["FRAME87"], self.links["FRAME105"],
            (0.0, 0.0, 105.0), (0.0, 1.0, 0.0),
            -ROLL_LIMIT_DEG, ROLL_LIMIT_DEG, "angle",
        )
        self.add_joint(
            mm, "J_PLUNGER", M.JointDefine.Type.Slider,
            self.links["BASE"], self.links["PLUNGER"],
            (0.0, 0.0, 50.0), (0.0, 0.0, 1.0),
            0.0, PLUNGER_STROKE, "linear",
        )

    # -----------------------------------------------------------------
    #  Motion: пружины
    # -----------------------------------------------------------------
    def add_spring(self, mm, name, link_action, link_reaction,
                   point_action, point_reaction, stiffness, free_length):
        builder = mm.Springs.CreateSpringBuilder(M.Spring.Null)
        builder.Name = name
        try:
            builder.ActionLink.Value = link_action
        except Exception:
            _set(builder, "ActionLink", link_action)
        try:
            builder.ReactionLink.Value = link_reaction
        except Exception:
            _set(builder, "ReactionLink", link_reaction)
        builder.ActionPoint = self.point(point_action)
        builder.ReactionPoint = self.point(point_reaction)
        set_expr(self.sim_part, builder.StiffnessExpression, stiffness)
        set_expr(self.sim_part, builder.FreeLengthExpression, free_length)
        try:
            builder.Validate()
        except Exception as exc:
            self.log("    ! Validate %s: %s" % (name, exc))
        spring = builder.Commit()
        builder.Destroy()
        self.springs[name] = spring
        self.log("  Пружина %s" % name)
        return spring

    def build_springs(self, mm):
        # Боковые пружины: плита 79 <-> основание.
        # При наклоне рамки 105 вокруг Y точки плиты на Y=±40 идут
        # вверх/вниз — одна пружина сжимается, другая растягивается.
        self.add_spring(
            mm, "SPRING_FWD",
            self.links["FRAME105"], self.links["BASE"],
            (0.0, 40.0, 94.0), (0.0, 40.0, 20.0),
            SPRING_STIFFNESS, SPRING_FREE_LENGTH,
        )
        self.add_spring(
            mm, "SPRING_AFT",
            self.links["FRAME105"], self.links["BASE"],
            (0.0, -40.0, 94.0), (0.0, -40.0, 20.0),
            SPRING_STIFFNESS, SPRING_FREE_LENGTH,
        )
        # Центральная пружина плунжера
        self.add_spring(
            mm, "SPRING_CNTR",
            self.links["PLUNGER"], self.links["BASE"],
            (0.0, 0.0, 50.0), (0.0, 0.0, 20.0),
            SPRING_STIFFNESS, SPRING_CNTR_FREE,
        )

    # -----------------------------------------------------------------
    #  Motion: драйверы и решение
    # -----------------------------------------------------------------
    def add_driver(self, mm, name, joint, amplitude, frequency, phase):
        builder = mm.JointDrivers.CreateJointDriverBuilder(M.JointDriver.Null)
        builder.Name = name
        try:
            builder.Joint.Value = joint
        except Exception:
            _set(builder, "Joint", joint)
        operation = builder.DriverMultiOperations.MotionEulerAngle1
        operation.TypeOption = M.DriverOperation.Type.Harmonic
        operation.IntegrationTypeOption = M.DriverOperation.IntegrationType.Displacement
        set_expr(self.sim_part, operation.AmplitudeExpression, amplitude)
        set_expr(self.sim_part, operation.FrequencyExpression, frequency)
        set_expr(self.sim_part, operation.PhaseAngleExpression, phase)
        driver = builder.Commit()
        builder.Destroy()
        self.log("  Драйвер %s" % name)
        return driver

    def build_animation(self, mm):
        self.log("Драйверы и решение ...")
        self.add_driver(mm, "DRV_PITCH", self.joints["J_PITCH"],
                        PITCH_LIMIT_DEG, 0.5, 0.0)
        self.add_driver(mm, "DRV_ROLL", self.joints["J_ROLL"],
                        ROLL_LIMIT_DEG, 0.5, 90.0)

        solution_builder = mm.MotionSolutions.CreateSolutionBuilder(
            M.MotionSolution.Null
        )
        solution_builder.Name = "SOL_IMRUV"
        solution_builder.SolutionType = M.MotionSolutionBuilder.SolutionTypes.Normal
        solution_builder.AnalysisType = M.MotionSolutionBuilder.AnalysisTypes.Dynamic
        solution_builder.Step = 200
        set_expr(self.sim_part, solution_builder.TimeExpression, 2.0)
        solution = solution_builder.Commit()
        solution_builder.Destroy()
        self.log("  Решение SOL_IMRUV")
        try:
            solution.SolveNormalRunSolution()
            self.log("  Решение выполнено. Откройте Animation в Motion.")
        except Exception as exc:
            self.log("  ! Решение не выполнено: %s" % exc)
        return solution

    # -----------------------------------------------------------------
    #  Motion: создание Simulation
    # -----------------------------------------------------------------
    def build_motion(self):
        self.log("Создание Simulation (NX Motion) ...")
        if M is None:
            self.log("  ! Модуль NXOpen.Motion недоступен (%s)." % _MOTION_IMPORT_ERROR)
            self.log("  ! Кинематика пропущена: сборка и ограничения созданы.")
            return
        try:
            motion_session = self.session.MotionSession
        except Exception as exc:
            self.log("  ! MotionSession недоступен: %s" % exc)
            return

        try:
            motion_session.CreateSimulation(self.asm)
        except Exception as exc:
            self.log("  ! CreateSimulation: %s" % exc)
            return

        sim_part = None
        try:
            for part in self.session.Parts:
                try:
                    if part is not None and (part.FullPath or "").lower().endswith(".sim"):
                        sim_part = part
                        break
                except Exception:
                    continue
        except Exception:
            sim_part = None

        if sim_part is None:
            self.log("  ! Файл .sim не найден — Motion не создан.")
            return

        try:
            motion_session.InitializeSimulation(sim_part)
        except Exception as exc:
            self.log("  ! InitializeSimulation: %s" % exc)

        self.sim_part = sim_part
        try:
            self.session.Parts.SetWork(sim_part)
        except Exception:
            pass

        try:
            mm = sim_part.MotionManager
        except Exception as exc:
            self.log("  ! MotionManager: %s" % exc)
            return

        self.build_links(mm)
        self.build_joints(mm)
        self.build_springs(mm)

        if RUN_ANIMATION:
            self.build_animation(mm)
        else:
            self.log("  Драйверы не создаются (RUN_ANIMATION = False).")
            self.log("  Используйте Drag / Articulation в приложении Motion.")

        try:
            count = motion_session.CalculateGrueblerCount(self.asm)
            self.log("  Число Грублера: %s" % count)
        except Exception:
            pass

        try:
            sim_path = sim_part.FullPath
        except Exception:
            sim_path = os.path.join(WORK_DIR, "IMRUV_assembly", "motion_1.sim")
        try:
            sim_part.Save(
                NXOpen.BasePart.SaveComponents.TrueValue,
                NXOpen.BasePart.CloseAfterSave.FalseValue,
            )
            self.log("  Simulation сохранён: %s" % sim_path)
        except Exception as exc:
            self.log("  ! Не удалось сохранить Simulation: %s" % exc)

    # -----------------------------------------------------------------
    #  Главная последовательность
    # -----------------------------------------------------------------
    def run(self):
        self.log("=" * 70)
        self.log("ИМРУВ — сборка, ограничения и кинематика в NX")
        self.log("=" * 70)

        if not os.path.isdir(WORK_DIR):
            os.makedirs(WORK_DIR)
            self.log("Создана рабочая папка: %s" % WORK_DIR)

        if BUILD_PARTS:
            self.build_parts()

        if BUILD_ASSEMBLY:
            self.build_assembly()

        if BUILD_CONSTRAINTS and self.asm is not None:
            self.build_assembly_constraints()

        if BUILD_MOTION:
            if self.asm is None:
                self.log("! Сборка не создана — Motion пропущен.")
            else:
                self.build_motion()

        self.log("=" * 70)
        self.log("Готово.")
        self.log("  Сборка: %s" % os.path.join(WORK_DIR, ASM_NAME + ".prt"))
        if self.sim_part is not None:
            try:
                self.log("  Simulation: %s" % self.sim_part.FullPath)
            except Exception:
                self.log("  Simulation: папка IMRUV_assembly\\motion_1.sim")
        self.log("=" * 70)


def main():
    builder = ImruvNxBuilder()
    builder.run()


if __name__ == "__main__":
    main()
