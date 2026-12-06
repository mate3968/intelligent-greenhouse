"""Small drawing helper for the report's diagrams: boxes, arrows and text.

Coordinates and sizes are in points (1/72 inch), the same unit Word uses, so
a diagram drawn 415 pt wide fills the text width of the report exactly.
"""

from PIL import Image, ImageDraw, ImageFont

_FONTS = {(False, False): 'arial.ttf', (True, False): 'arialbd.ttf',
          (False, True): 'ariali.ttf', (True, True): 'arialbi.ttf'}


class Canvas:
    def __init__(self, width, height, scale=6, supersample=2):
        self.width, self.height = width, height
        self.scale = scale                  # output pixels per point (6 = 432 dpi)
        self.k = scale * supersample        # drawing pixels per point
        self.supersample = supersample
        self.image = Image.new('RGB', (round(width * self.k), round(height * self.k)), 'white')
        self.draw = ImageDraw.Draw(self.image)

    def _px(self, value):
        return round(value * self.k)

    def font(self, size, bold=False, italic=False):
        return ImageFont.truetype('C:/Windows/Fonts/' + _FONTS[(bold, italic)], self._px(size))

    def text_width(self, text, size, bold=False):
        return self.font(size, bold).getlength(text) / self.k

    def text(self, x, y, text, size=8, bold=False, italic=False, color='#000000', anchor='mm'):
        """One line of text. `anchor` is Pillow's: l/m/r for x, then a/m/s/d for y."""
        self.draw.text((self._px(x), self._px(y)), text, font=self.font(size, bold, italic),
                       fill=color, anchor=anchor)

    def lines(self, x, y, lines, size=8, leading=None, color='#000000', anchor='ma', bold=False):
        """Several lines starting at y, each anchored at x."""
        leading = leading or size * 1.3
        for i, line in enumerate(lines):
            self.text(x, y + i * leading, line, size, bold, color=color, anchor=anchor)

    def box(self, x, y, w, h, fill='#ffffff', outline='#444444', width=0.8, radius=4, dash=None):
        xy = [self._px(x), self._px(y), self._px(x + w), self._px(y + h)]
        if dash is None:
            self.draw.rounded_rectangle(xy, self._px(radius), fill=fill, outline=outline,
                                        width=max(1, self._px(width)))
            return
        self.draw.rounded_rectangle(xy, self._px(radius), fill=fill)
        r = radius
        for (x1, y1, x2, y2) in [(x + r, y, x + w - r, y), (x + r, y + h, x + w - r, y + h),
                                 (x, y + r, x, y + h - r), (x + w, y + r, x + w, y + h - r)]:
            self.line([(x1, y1), (x2, y2)], outline, width, dash=dash)
        d = 2 * r
        for (cx, cy, start) in [(x, y, 180), (x + w - d, y, 270), (x + w - d, y + h - d, 0),
                                (x, y + h - d, 90)]:
            self.draw.arc([self._px(cx), self._px(cy), self._px(cx + d), self._px(cy + d)],
                          start, start + 90, fill=outline, width=max(1, self._px(width)))

    def line(self, points, color='#333333', width=0.9, dash=None):
        w = max(1, self._px(width))
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            if dash is None:
                self.draw.line([self._px(x1), self._px(y1), self._px(x2), self._px(y2)],
                               fill=color, width=w)
                continue
            on, off = dash
            length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            ux, uy = (x2 - x1) / length, (y2 - y1) / length
            at = 0.0
            while at < length:
                end = min(at + on, length)
                self.draw.line([self._px(x1 + ux * at), self._px(y1 + uy * at),
                                self._px(x1 + ux * end), self._px(y1 + uy * end)],
                               fill=color, width=w)
                at += on + off

    def _head(self, tip, origin, color, size):
        (x, y), (ox, oy) = tip, origin
        length = ((x - ox) ** 2 + (y - oy) ** 2) ** 0.5
        ux, uy = (x - ox) / length, (y - oy) / length
        bx, by = x - ux * size, y - uy * size
        half = size * 0.42
        self.draw.polygon([(self._px(x), self._px(y)),
                           (self._px(bx - uy * half), self._px(by + ux * half)),
                           (self._px(bx + uy * half), self._px(by - ux * half))], fill=color)

    def arrow(self, points, color='#333333', width=0.9, head=5, both=False, dash=None):
        """A line through the points with an arrow head at the end (and the start if `both`)."""
        points = list(points)
        trimmed = list(points)
        # Stop the line inside the head so its square end does not show past the tip.
        for index, other in ((-1, -2),) + (((0, 1),) if both else ()):
            (x, y), (ox, oy) = points[index], points[other]
            length = ((x - ox) ** 2 + (y - oy) ** 2) ** 0.5
            trimmed[index] = (x - (x - ox) / length * head * 0.6, y - (y - oy) / length * head * 0.6)
        self.line(trimmed, color, width, dash)
        self._head(points[-1], points[-2], color, head)
        if both:
            self._head(points[0], points[1], color, head)

    def diamond(self, cx, cy, w, h, fill='#ffffff', outline='#444444', width=0.8):
        points = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
        self.draw.polygon([(self._px(x), self._px(y)) for x, y in points], fill=fill,
                          outline=outline, width=max(1, self._px(width)))

    def ellipse(self, cx, cy, w, h, fill='#ffffff', outline='#444444', width=0.8):
        self.draw.ellipse([self._px(cx - w / 2), self._px(cy - h / 2), self._px(cx + w / 2),
                           self._px(cy + h / 2)], fill=fill, outline=outline,
                          width=max(1, self._px(width)))

    def actor(self, cx, top, label, size=7.5, color='#333333'):
        """A UML stick figure with its name below; about 46 pt tall with the label."""
        self.ellipse(cx, top + 5, 10, 10, outline=color)
        self.line([(cx, top + 10), (cx, top + 24)], color)
        self.line([(cx - 9, top + 15), (cx + 9, top + 15)], color)
        self.line([(cx, top + 24), (cx - 7, top + 34)], color)
        self.line([(cx, top + 24), (cx + 7, top + 34)], color)
        self.lines(cx, top + 37, label.split('\n'), size, leading=size * 1.2, color='#000000')

    def save(self, path):
        size = (round(self.width * self.scale), round(self.height * self.scale))
        image = self.image.resize(size, Image.LANCZOS) if self.supersample > 1 else self.image
        dpi = 72 * self.scale
        image.save(path, dpi=(dpi, dpi), optimize=True)
        return path
