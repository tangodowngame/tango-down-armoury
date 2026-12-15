class Frame:

    SIDE = 1

    def __init__(self, reference, ref_w, ref_h, muzzle_col, butt_col, overall, grip_col,
                 grip_row):
        self.reference = reference
        self.ref_w, self.ref_h = ref_w, ref_h
        self.muzzle_col, self.butt_col = muzzle_col, butt_col
        self.overall = overall
        self.grip_col, self.grip_row = grip_col, grip_row
        self.mm_per_px = overall * 1000.0 / abs(butt_col - muzzle_col)

    def px(self, n):
        return n * self.mm_per_px / 1000.0

    @staticmethod
    def mm(n):
        return n / 1000.0

    def Y(self, col):
        return self.px(self.SIDE * (col - self.grip_col))

    def Z(self, row):
        return self.px(self.grip_row - row)

    def P(self, col, row):
        return (self.Y(col), self.Z(row))


class RightFrame(Frame):

    SIDE = -1
