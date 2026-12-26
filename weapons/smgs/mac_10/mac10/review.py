import bpy
from mathutils import Vector

from weapon_kit import review

from . import frame

Y, Z = frame.Y, frame.Z


class Close(review.Review):
    """The side view from where the picture was taken, close by, so that the two can be laid over one another."""

    def side(self, scene, path, whole=False):
        if whole:
            return super().side(scene, path, whole)
        review._setup(scene)
        f = self.frame
        eye = Vector((-frame.AWAY, Y(frame.MIDDLE_COL), Z(frame.MIDDLE_ROW)))
        cam = review.camera(scene, eye, eye + Vector((1, 0, 0)))
        width = f.ref_w * frame.SCALE
        cam.data.lens = cam.data.sensor_width * frame.AWAY / width
        cam.data.shift_x = (f.ref_w / 2 - frame.MIDDLE_COL) / f.ref_w
        cam.data.shift_y = (frame.MIDDLE_ROW - f.ref_h / 2) / f.ref_w
        review.render(scene, path, f.ref_w * self.scale, f.ref_h * self.scale)
        cam.data.shift_x = cam.data.shift_y = 0.0
        return path

    def beside(self, scene, out):
        pass


THREEQ = ((0, Y(400), Z(300)), (0.62, -0.52, 0.22), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(400), Z(300)), (-0.62, -0.52, 0.22), 50),
    "threeq_rear": ((0, Y(300), Z(250)), (-0.36, 0.50, 0.22), 50),
    "detail_top": ((0, Y(420), Z(60)), (-0.10, 0.16, 0.30), 50),
    "detail_under": ((0, Y(400), Z(300)), (-0.20, -0.16, -0.24), 50),
    "detail_port": ((0, Y(360), Z(115)), (-0.22, -0.02, 0.06), 50),
    "detail_controls": ((0, Y(540), Z(210)), (0.24, -0.04, 0.0), 50),
    "detail_front": ((0, Y(680), Z(130)), (-0.12, -0.26, 0.06), 50),
}
REVIEW = Close(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0, reference_mask=lambda rgb: rgb.mean(axis=2) < 0.75)
