"""
Задача взята из курса Добрый, добрый Python Сергея Балакирева
На плоскости размером rect_width x rect_height (ширина x высота) размещены непересекающиеся прямоугольники
одинаковых размеров w x h, следующих друг за другом.
Необходимо вычислить общее число прямоугольников не умещающихся целиком на плоскости.
Результат (количество не умещающихся прямоугольников) сохранить в переменной total.
Программу реализовать без применения условных операторов, только используя изученный материал.
"""

# Решение 1

rect_width, rect_height, w, h = map(int, input().split())

total = (rect_width % w != 0) * (rect_height // h) + (rect_height % h != 0) * (rect_width // w) + (rect_width % w != 0 and rect_height % h != 0)

# Решение 2 - если без bool

rect_width, rect_height, w, h = map(int, input().split())
from math import ceil, floor
a = ceil(rect_width / w)
b = ceil(rect_height / h)
c = floor(rect_width / w)
d = floor(rect_height / h)

total = a * b - c * d
