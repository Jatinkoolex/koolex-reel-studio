"""Soft music written for each film (never a loop from the internet), ducked under the voice, plus sound effects."""
import os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'engine'))
import audio
SR = 44100
f0 = lambda m: 440 * 2 ** ((m - 69) / 12)
bp = lambda x, kind, fc: sosfilt(butter(2, fc, kind, fs=SR, output='sos'), x)
MOODS = {  # bpm, chords (midi), melody pattern, instrument
    'night': (76, [[50, 57, 60, 64, 65], [46, 53, 57, 62, 65], [53, 57, 60, 64, 67], [48, 55, 59, 62, 64]], [0, 3, 2, 4, 3, 2, 1, 2], 'rhodes'),
    'warm': (88, [[53, 57, 60, 64, 69], [52, 55, 60, 64, 67], [50, 57, 60, 65, 69], [46, 53, 58, 62, 65]], [4, 2, 3, 1, 4, 3, 2, 3], 'piano'),
    'play': (102, [[48, 55, 60, 64, 67], [45, 52, 57, 60, 64], [50, 57, 60, 65, 69], [43, 50, 55, 59, 65]], [0, 2, 4, 2, 3, 4, 2, 1], 'pluck'),
    'bright': (96, [[55, 59, 62, 66, 71], [52, 59, 62, 67, 71], [48, 55, 60, 64, 71], [50, 57, 62, 66, 69]], [2, 4, 3, 4, 1, 3, 2, 4], 'mallet'),
    'chip': (138, [[48, 60, 64, 67, 72], [43, 59, 62, 67, 71], [45, 60, 64, 69, 72], [41, 60, 65, 69, 72]], [4, 2, 3, 1, 4, 3, 4, 2], 'chip'),
    'indie': (104, [[48, 60, 64, 67, 72], [43, 59, 62, 67, 74], [45, 60, 64, 69, 76], [41, 60, 65, 69, 72]], [4, 1, 3, 2, 4, 3, 1, 2], 'uke'),
    'safari': (84, [[50, 57, 62, 65, 69], [48, 55, 60, 64, 67], [46, 53, 58, 62, 65], [45, 52, 57, 61, 64]], [0, 4, 2, 3, 1, 4, 3, 2], 'mallet'),
    'funk': (108, [[45, 57, 60, 64, 67], [50, 57, 60, 65, 69], [43, 55, 59, 62, 65], [48, 55, 59, 64, 67]], [0, 3, 1, 4, 2, 0, 3, 2], 'pluck'),
    'mystic': (78, [[50, 57, 62, 66, 69], [51, 58, 63, 67, 70], [50, 57, 62, 66, 69], [48, 55, 60, 64, 67]], [0, 4, 3, 4, 2, 3, 1, 2], 'uke'),
    'lux': (70, [[45, 52, 57, 60, 64], [41, 53, 57, 60, 65], [50, 53, 57, 62, 65], [40, 52, 56, 59, 64]], [4, 2, 3, 1, 4, 2, 1, 3], 'piano'),
    'river': (84, [[50, 57, 62, 64, 69], [47, 54, 59, 62, 66], [43, 55, 59, 62, 66], [45, 57, 61, 64, 69]], [1, 2, 4, 3, 2, 4, 1, 2], 'uke'),
    'swing': (100, [[50, 57, 60, 65, 69], [43, 53, 59, 62, 65], [48, 55, 59, 64, 67], [45, 55, 61, 64, 67]], [3, 1, 4, 2, 3, 4, 2, 1], 'mallet'),
    'rail': (106, [[45, 57, 60, 64, 69], [43, 55, 59, 62, 67], [41, 57, 60, 65, 69], [48, 55, 60, 64, 67]], [1, 1, 3, 2, 4, 3, 2, 3], 'pluck'),
    'maa': (76, [[48, 60, 64, 67, 71], [45, 57, 60, 64, 67], [41, 57, 60, 65, 72], [43, 55, 59, 62, 69]], [3, 2, 4, 3, 1, 2, 3, 4], 'piano'),
    'daud': (128, [[45, 57, 60, 64, 69], [41, 57, 60, 65, 69], [48, 60, 64, 67, 72], [43, 59, 62, 67, 71]], [2, 2, 3, 2, 4, 3, 2, 1], 'stab'),
    'khilone': (92, [[53, 60, 65, 69, 72], [50, 57, 62, 65, 69], [46, 58, 62, 65, 70], [48, 55, 60, 64, 70]], [4, 2, 3, 1, 2, 4, 3, 2], 'mallet'),
    'lehar': (88, [[52, 59, 64, 68, 71], [49, 56, 61, 64, 68], [45, 57, 61, 64, 68], [47, 54, 59, 63, 68]], [2, 4, 3, 1, 3, 2, 4, 1], 'rhodes'),
    'pinjra': (80, [[49, 56, 61, 64, 68], [45, 57, 61, 64, 68], [52, 59, 64, 68, 71], [47, 54, 59, 63, 66]], [4, 3, 2, 4, 1, 3, 2, 3], 'piano'),
    'comic': (114, [[52, 59, 62, 67, 71], [45, 57, 60, 64, 67], [50, 57, 60, 66, 69], [43, 59, 62, 67, 71]], [4, 1, 3, 4, 2, 4, 1, 3], 'uke'),
    'rocket': (94, [[42, 57, 61, 64, 69], [38, 57, 62, 66, 69], [45, 57, 61, 64, 71], [40, 56, 59, 64, 68]], [1, 3, 4, 2, 3, 4, 2, 4], 'rhodes'),
    'shatranj': (82, [[45, 57, 60, 64, 71], [50, 57, 62, 65, 69], [52, 56, 59, 64, 68], [45, 57, 60, 64, 69]], [2, 3, 4, 3, 2, 1, 2, 4], 'mallet'),
    'gallery': (76, [[43, 55, 59, 62, 66], [48, 55, 60, 64, 67], [45, 57, 60, 64, 67], [50, 54, 57, 62, 66]], [1, 3, 2, 4, 3, 2, 4, 3], 'mallet'),
    'cheenti': (96, [[48, 60, 64, 67, 72], [53, 60, 65, 69, 72], [50, 57, 62, 65, 69], [55, 59, 62, 67, 71]], [1, 2, 3, 2, 4, 3, 2, 3], 'mallet'),
    'safar': (88, [[41, 53, 57, 60, 67], [48, 55, 60, 64, 67], [50, 57, 60, 65, 69], [46, 58, 62, 65, 69]], [1, 2, 4, 3, 2, 4, 3, 2], 'mallet'),
    'ekpercent': (104, [[48, 60, 64, 67, 70], [53, 57, 60, 63, 69], [46, 58, 62, 65, 68], [55, 59, 62, 65, 71]], [1, 3, 2, 4, 2, 3, 1, 4], 'mallet'),
    'signal': (112, [[43, 55, 59, 62, 67], [48, 55, 60, 64, 67], [40, 55, 59, 64, 67], [50, 57, 62, 66, 69]], [1, 2, 4, 2, 3, 2, 4, 3], 'mallet'),
    'jinn': (92, [[45, 57, 60, 64, 69], [46, 58, 62, 65, 70], [45, 57, 61, 64, 67], [50, 57, 62, 65, 69]], [1, 2, 3, 4, 3, 2, 4, 1], 'mallet'),
    'iceberg': (74, [[41, 53, 57, 60, 64], [45, 57, 60, 64, 67], [38, 53, 57, 60, 65], [43, 55, 58, 62, 65]], [1, 3, 4, 2, 3, 4, 2, 1], 'mallet'),
    'tapri': (80, [[48, 55, 64, 67, 71], [45, 57, 60, 64, 67], [41, 53, 57, 60, 64], [43, 55, 59, 65, 67]], [1, 3, 2, 3, 4, 3, 2, 3], 'mallet'),
    'commentary': (118, [[43, 55, 59, 62, 67], [48, 60, 64, 67, 72], [45, 57, 60, 64, 69], [50, 57, 62, 66, 69]], [1, 4, 2, 3, 1, 4, 3, 2], 'mallet'),
    'khoya': (98, [[46, 58, 62, 65, 70], [51, 58, 63, 67, 70], [48, 55, 60, 63, 67], [53, 57, 60, 65, 69]], [1, 0, 3, 2, 4, 2, 3, 1], 'mallet'),
    'domino': (108, [[48, 60, 64, 67, 71], [45, 57, 60, 64, 67], [41, 53, 57, 60, 65], [43, 55, 59, 62, 67]], [1, 2, 3, 4, 1, 2, 3, 4], 'mallet'),
    'scanner': (100, [[45, 57, 60, 64, 71], [43, 55, 59, 62, 69], [41, 53, 57, 60, 67], [40, 52, 55, 59, 66]], [1, 1, 3, 2, 1, 4, 2, 3], 'mallet'),
    'balcony': (86, [[46, 58, 62, 65, 69], [43, 55, 58, 62, 65], [51, 58, 63, 67, 70], [53, 57, 60, 63, 69]], [1, 3, 2, 4, 1, 2, 3, 2], 'mallet'),
    'vending': (110, [[48, 60, 64, 67, 72], [53, 60, 65, 69, 72], [45, 57, 60, 64, 69], [55, 59, 62, 67, 71]], [1, 0, 2, 0, 3, 4, 2, 0], 'mallet'),
    'aaina': (80, [[45, 57, 60, 64, 69], [41, 53, 57, 60, 65], [48, 55, 60, 64, 67], [43, 55, 59, 62, 67]], [1, 2, 3, 4, 3, 2, 3, 1], 'mallet'),
    'samay': (104, [[50, 57, 62, 66, 69], [46, 58, 62, 65, 70], [43, 55, 59, 62, 67], [45, 57, 61, 64, 69]], [1, 3, 4, 2, 0, 3, 4, 1], 'mallet'),
    'bhoot': (98, [[45, 57, 60, 64, 68], [44, 56, 59, 62, 68], [41, 53, 57, 60, 65], [40, 56, 59, 62, 64]], [1, 0, 3, 0, 2, 0, 4, 2], 'mallet'),
    'lori': (66, [[48, 60, 64, 67, 72], [45, 57, 60, 64, 69], [41, 57, 60, 65, 69], [43, 55, 59, 62, 67]], [1, 3, 2, 4, 3, 2, 1, 0], 'mallet'),
    'origami': (92, [[50, 57, 62, 64, 69], [47, 59, 62, 66, 69], [43, 55, 59, 62, 66], [45, 57, 61, 64, 69]], [1, 3, 0, 4, 2, 0, 3, 1], 'mallet'),
    'dakiya': (102, [[48, 60, 64, 67, 69], [45, 57, 60, 64, 67], [53, 60, 65, 69, 72], [43, 59, 62, 67, 69]], [1, 2, 3, 1, 4, 3, 2, 0], 'mallet'),
    'marks': (100, [[53, 57, 60, 65, 69], [50, 57, 62, 65, 69], [46, 58, 62, 65, 70], [48, 55, 60, 64, 67]], [1, 2, 0, 3, 4, 0, 2, 3], 'mallet'),
    'vimaan': (96, [[52, 59, 64, 68, 71], [49, 56, 61, 64, 68], [45, 57, 61, 64, 69], [47, 59, 63, 66, 71]], [1, 2, 3, 4, 2, 3, 1, 3], 'mallet'),
    'haathi': (84, [[45, 57, 60, 64, 69], [50, 57, 62, 65, 69], [43, 55, 59, 62, 67], [48, 55, 60, 64, 67]], [1, 0, 2, 3, 0, 4, 2, 1], 'mallet'),
    'nai': (106, [[50, 57, 62, 66, 69], [45, 57, 61, 64, 69], [47, 59, 62, 66, 71], [43, 55, 59, 62, 67]], [1, 0, 3, 2, 0, 4, 0, 3], 'mallet'),
    'pipe': (108, [[48, 60, 64, 67, 71], [45, 57, 60, 64, 67], [50, 57, 62, 65, 69], [43, 55, 59, 62, 67]], [1, 3, 2, 0, 4, 3, 0, 2], 'mallet'),
    'tota': (112, [[50, 57, 62, 65, 69], [48, 55, 60, 64, 67], [46, 58, 62, 65, 70], [45, 57, 61, 64, 69]], [1, 0, 2, 3, 0, 2, 4, 0], 'mallet'),
    'shehad': (94, [[53, 60, 64, 67, 72], [50, 57, 60, 65, 69], [46, 58, 62, 65, 69], [48, 60, 64, 67, 70]], [1, 2, 3, 2, 4, 3, 1, 2], 'mallet'),
    'dadaji': (104, [[43, 55, 59, 62, 67], [52, 59, 62, 67, 71], [48, 55, 60, 64, 67], [50, 57, 60, 62, 66]], [1, 0, 2, 0, 3, 2, 0, 4], 'mallet'),
    'concert': (116, [[45, 57, 60, 64, 69], [41, 53, 57, 60, 65], [48, 55, 60, 64, 67], [43, 55, 59, 62, 67]], [1, 0, 3, 0, 2, 4, 0, 3], 'mallet'),
    'class': (102, [[53, 60, 65, 69, 72], [50, 57, 62, 65, 69], [46, 58, 62, 65, 70], [48, 55, 60, 64, 67]], [1, 0, 0, 3, 2, 0, 4, 0], 'mallet'),
    'dophone': (108, [[50, 57, 62, 66, 69], [43, 55, 59, 62, 67], [47, 59, 62, 66, 71], [45, 57, 61, 64, 69]], [1, 0, 2, 4, 0, 3, 0, 2], 'mallet'),
    'chalaan': (100, [[48, 55, 60, 64, 67], [45, 57, 60, 64, 69], [50, 57, 62, 65, 69], [43, 55, 59, 65, 67]], [1, 0, 0, 2, 3, 0, 4, 0], 'mallet'),
    'magnet': (106, [[52, 59, 64, 67, 71], [48, 55, 60, 64, 67], [55, 59, 62, 67, 71], [50, 57, 62, 66, 69]], [1, 3, 0, 2, 4, 0, 3, 2], 'mallet'),
    'rassa': (114, [[45, 57, 60, 64, 69], [43, 55, 59, 62, 67], [41, 53, 57, 60, 65], [43, 55, 59, 62, 67]], [1, 0, 1, 3, 0, 2, 4, 0], 'mallet'),
    'talaab': (88, [[50, 57, 62, 66, 69], [47, 59, 62, 66, 69], [43, 55, 59, 62, 66], [45, 57, 61, 64, 67]], [1, 2, 4, 3, 2, 3, 1, 0], 'mallet'),
    'ganna': (110, [[53, 60, 65, 69, 72], [48, 55, 60, 64, 67], [50, 57, 62, 65, 69], [46, 58, 62, 65, 70]], [1, 0, 3, 0, 2, 0, 4, 3], 'mallet'),
    'toll': (100, [[45, 52, 57, 60, 64], [41, 53, 57, 60, 64], [48, 55, 60, 64, 67], [43, 55, 59, 62, 67]], [1, 0, 2, 3, 0, 4, 2, 0], 'mallet'),
    'murga': (116, [[55, 59, 62, 67, 71], [48, 55, 60, 64, 67], [50, 57, 62, 66, 69], [55, 62, 67, 71, 74]], [1, 3, 2, 3, 1, 4, 2, 0], 'mallet'),
    'jugnu': (76, [[48, 55, 62, 64, 71], [45, 52, 60, 64, 67], [41, 53, 60, 64, 67], [43, 55, 59, 62, 69]], [1, 2, 3, 4, 3, 2, 4, 0], 'mallet'),
    'moza': (120, [[48, 55, 60, 64, 69], [53, 60, 65, 69, 72], [50, 57, 62, 65, 69], [43, 55, 59, 65, 67]], [1, 0, 2, 4, 0, 3, 0, 2], 'mallet'),
    'library': (84, [[53, 57, 60, 64, 67], [50, 57, 60, 65, 69], [46, 53, 58, 62, 65], [48, 55, 58, 64, 70]], [1, 0, 2, 3, 0, 2, 4, 0], 'mallet'),
    'girgit': (106, [[52, 59, 64, 67, 71], [57, 60, 64, 69, 72], [50, 57, 62, 66, 69], [47, 54, 59, 63, 69]], [1, 4, 0, 3, 2, 0, 3, 1], 'mallet'),
    'band': (124, [[50, 57, 62, 66, 69], [55, 62, 67, 71, 74], [45, 57, 61, 64, 69], [50, 62, 66, 69, 74]], [1, 3, 1, 4, 2, 3, 1, 0], 'mallet'),
    'gps': (102, [[57, 60, 64, 69, 72], [53, 60, 65, 69, 72], [48, 55, 60, 64, 71], [55, 59, 62, 67, 69]], [1, 0, 3, 1, 0, 4, 2, 0], 'mallet'),
    'puzzle': (96, [[52, 59, 64, 68, 71], [49, 56, 61, 64, 68], [57, 61, 64, 69, 73], [47, 59, 63, 66, 71]], [1, 2, 0, 3, 4, 0, 2, 3], 'mallet'),
    'chashma': (112, [[51, 58, 63, 67, 70], [56, 60, 63, 68, 72], [48, 55, 60, 63, 67], [58, 62, 65, 68, 74]], [1, 0, 2, 0, 3, 1, 4, 0], 'mallet'),
    'matka': (90, [[50, 57, 62, 65, 69], [48, 55, 60, 64, 67], [46, 53, 58, 62, 65], [45, 57, 60, 64, 69]], [1, 2, 0, 4, 3, 2, 0, 1], 'mallet'),
    'fridge': (82, [[57, 60, 64, 67, 71], [50, 57, 60, 65, 69], [55, 59, 62, 65, 69], [48, 55, 59, 64, 67]], [1, 0, 0, 3, 2, 0, 4, 0], 'mallet'),
    'mirchi': (118, [[52, 59, 64, 67, 71], [57, 64, 69, 72, 76], [50, 57, 62, 65, 69], [47, 59, 62, 66, 71]], [1, 2, 4, 0, 3, 1, 0, 2], 'mallet'),
    'chuha': (108, [[50, 53, 57, 62, 65], [46, 53, 58, 62, 65], [55, 58, 62, 67, 70], [45, 57, 61, 64, 67]], [1, 0, 3, 0, 1, 0, 4, 2], 'mallet'),
    'ragtime': (112, [[48, 60, 64, 67, 72], [45, 57, 61, 64, 67], [50, 60, 62, 66, 69], [43, 59, 62, 65, 67]], [0, 4, 2, 4, 3, 1, 4, 2], 'piano'),
    'baraat': (116, [[50, 57, 62, 66, 69], [55, 59, 62, 67, 71], [57, 61, 64, 69, 73], [50, 57, 62, 66, 74]], [4, 3, 4, 2, 3, 1, 2, 4], 'pluck'),
    'news': (120, [[45, 57, 60, 64, 69], [41, 57, 60, 65, 69], [48, 55, 60, 64, 67], [43, 55, 59, 62, 67]], [4, 4, 2, 4, 3, 3, 1, 3], 'stab'),
}


def tone(kind, f, d):
    t = np.arange(int(d * SR)) / SR
    if kind == 'rhodes':
        y = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 5) * np.sin(2 * np.pi * f * 14 * t) * .25 + .7 * np.exp(-t * 2.2) * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.5) * (1 + .12 * np.sin(2 * np.pi * 4.5 * t))
    elif kind == 'piano':
        y = sum(np.sin(2 * np.pi * f * n * (1 + .0004 * n * n) * t) * np.exp(-t * (1.3 + .9 * n)) / n ** 1.35 for n in range(1, 8))
    elif kind == 'mallet':
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.2) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 13)
    elif kind == 'chip':
        y = sum(np.sin(2 * np.pi * f * n * t) / n for n in (1, 3, 5, 7, 9)) * np.exp(-t * 5.5) * .8
    elif kind == 'uke':
        y = sum(np.sin(2 * np.pi * f * n * (1 + .0002 * n) * t) * np.exp(-t * (4.5 + 1.8 * n)) / n ** (.7 if n % 2 else 1.3) for n in range(1, 9)) * .75
    elif kind == 'stab':
        y = sum(np.sin(2 * np.pi * f * n * t + n) * np.exp(-t * (6 + n)) / n for n in range(1, 10)) * .8
    else:
        y = sum(np.sin(2 * np.pi * f * n * t) * np.exp(-t * (3.6 + 2.2 * n)) / n for n in range(1, 7))
    y[:90] *= np.linspace(0, 1, 90); k = min(len(y), 700); y[-k:] *= np.linspace(1, 0, k)
    return y


def music(T, mood, seed=1):
    bpm, ch, mel, ins = MOODS.get(mood, MOODS['warm']); R = np.random.default_rng(seed); N = int((T + 3) * SR); L, Rr, dr = np.zeros(N), np.zeros(N), np.zeros(N); b = 60 / bpm; bar = 4 * b
    def put(buf, y, t, g):
        i = int(max(0, t) * SR); n = min(len(y), N - i)
        if n > 0: buf[i:i + n] += y[:n] * g
    k = 0
    while k * bar < T:
        c, t0 = ch[k % 4], k * bar; full = k >= 1
        for j, m in enumerate(c[1:]):
            y = tone(ins if ins in ('rhodes', 'piano') else 'uke' if ins == 'uke' else 'rhodes', f0(m), bar * 1.05); p = .5 + .16 * (j - 1.5); d = j * .014 + R.normal(0, .004); put(L, y, t0 + d, .1 * (1 - p)); put(Rr, y, t0 + d, .1 * p)
        t = np.arange(int(bar * SR)) / SR; bs = np.sin(2 * np.pi * f0(c[0] - 12) * t) * np.minimum(1, t / .02) * np.exp(-t * .7); put(L, bs, t0, .13); put(Rr, bs, t0, .13)
        for j in range(8):
            if (k + j) % 7 == 3 or not full and j % 2: continue
            y = tone(ins, f0(c[mel[j] % 5] + 12), 1.3); p = .3 + .4 * (j % 2); d = R.normal(0, .006) + (.055 * b if j % 2 else 0); g = .085 * R.uniform(.75, 1.05); put(L, y, t0 + j * b / 2 + d, g * (1 - p)); put(Rr, y, t0 + j * b / 2 + d, g * p)
        if k >= 2:
            for j in range(4):
                tt = np.arange(int(.3 * SR)) / SR
                if j in (0, 2): put(dr, np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-tt * 38)) / SR) * np.exp(-tt * 13), t0 + j * b, .17)
                else: put(dr, bp(R.normal(0, 1, len(tt)), 'highpass', 1500) * np.exp(-tt * 30), t0 + j * b, .02)
            for j in range(8): tt = np.arange(int(.07 * SR)) / SR; put(dr, bp(R.normal(0, 1, len(tt)), 'highpass', 7000) * np.exp(-tt * 75), t0 + j * b / 2 + (.055 * b if j % 2 else 0), .012)
        k += 1
    ir_t = np.arange(int(1.8 * SR)) / SR
    out = []
    for i, x in enumerate((L, Rr)):
        ir = np.random.default_rng(9 + i).normal(0, 1, len(ir_t)) * np.exp(-ir_t * 3.6); ir = bp(ir, 'lowpass', 4200); ir /= np.sqrt((ir ** 2).sum()); out.append(bp(x + .32 * fftconvolve(x, ir)[:N], 'lowpass', 6500) + dr)
    m = np.stack(out, 1)[:int(T * SR)]; e = int(1.6 * SR); m[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.3; return m


def own(k):
    """Extra effects: 8-bit game, pencil and paper."""
    R = np.random.default_rng(len(k)); sq = lambda f, d: np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .055
    n = lambda d: int(d * SR)
    if k == 'coin': t = np.arange(n(.32)) / SR; return bp(sq(np.where(t < .07, 988., 1319.), 0) * np.exp(-t * 9), 'lowpass', 7000)
    if k == 'jump': t = np.arange(n(.2)) / SR; return bp(sq(260 + 2600 * t, 0) * np.exp(-t * 9), 'lowpass', 5000)
    if k == 'zap': t = np.arange(n(.16)) / SR; return bp(sq(900 - 4200 * t, 0) * np.exp(-t * 14), 'lowpass', 5000) * .8
    if k == 'down': t = np.arange(n(.62)) / SR; return bp(sq(np.array([392., 330., 262., 196.])[np.minimum(3, (t / .15).astype(int))], 0) * np.exp(-(t % .15) * 6), 'lowpass', 4000)
    if k == 'power': t = np.arange(n(.62)) / SR; return bp(sq(np.array([523., 659., 784., 1047., 1319., 1568.])[np.minimum(5, (t / .075).astype(int))], 0) * np.exp(-np.maximum(0, t - .4) * 12), 'lowpass', 7000)
    if k == 'pen': d = n(.34); t = np.arange(d) / SR; return bp(bp(R.normal(0, 1, d), 'highpass', 2200), 'lowpass', 6500) * (.25 + .75 * np.abs(np.sin(2 * np.pi * 7 * t + R.uniform(0, 3)))) * np.minimum(1, t / .02) * np.minimum(1, (.34 - t) / .05) * .05
    if k == 'lehar': d = n(2.6); t = np.arange(d) / SR; return bp(bp(R.normal(0, 1, d), 'highpass', 250), 'lowpass', 2600) * np.sin(np.pi * np.minimum(1, t / 2.6) ** .7) ** 2 * (.8 + .2 * np.sin(2 * np.pi * 1.7 * t)) * .1
    if k == 'deep': d = n(1.1); t = np.arange(d) / SR; return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 1.2) + 32) / SR) * np.exp(-t * 3.2) * np.minimum(1, t / .02) * .2
    if k == 'power2': d = n(1.2); t = np.arange(d) / SR; return sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0, t - i * .07) * 4) * (t > i * .07) for i, f in enumerate((587, 740, 880, 1175, 1480))) * .035
    if k == 'flap': d = n(.95); y = np.zeros(d + 900); [y.__setitem__(slice(int(q * SR), int(q * SR) + 700), y[int(q * SR):int(q * SR) + 700] + R.normal(0, 1, 700) * np.exp(-np.arange(700) / 90) * R.uniform(.3, 1)) for q in R.uniform(0, .9, 85) ** 1.15 if int(q * SR) + 700 < d]; return bp(bp(y[:d], 'highpass', 900), 'lowpass', 6000) * .1
    if k == 'dingdong': d = n(1.9); t = np.arange(d) / SR; return sum(np.sin(2 * np.pi * f * (t - a)) * np.exp(-np.maximum(0, t - a) * 3) * (t > a) for f, a in ((784, 0), (659, .32), (523, .64))) * .075
    if k == 'train': d = n(2.6); t = np.arange(d) / SR; return (sum(np.sin(2 * np.pi * f * t) for f in (311, 370, 466)) * .03 * np.minimum(1, t / .05) * np.clip(1.1 - t, 0, 1) + bp(R.normal(0, 1, d), 'lowpass', 500) * .35 * np.abs(np.sin(2 * np.pi * 3.2 * t)) ** 6 * np.exp(-t * .7))
    if k == 'dice': d = n(.8); y = np.zeros(d + 900); [y.__setitem__(slice(int(q * SR), int(q * SR) + 800), y[int(q * SR):int(q * SR) + 800] + np.sin(2 * np.pi * 1700 * np.arange(800) / SR) * np.exp(-np.arange(800) / 110) * (1 - q)) for q in (0, .13, .25, .36, .45, .53, .6, .65)]; return y[:d] * .12
    if k == 'down2': d = n(1.1); t = np.arange(d) / SR; return np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 1.6) * (1 + .05 * np.sin(2 * np.pi * 9 * t))) / SR) * np.minimum(1, t / .02) * np.minimum(1, (1.1 - t) / .2) * .07
    if k == 'bell': d = n(1.5); t = np.arange(d) / SR; return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, q in ((1180, 3), (2360 * 1.01, 4), (3170, 6))) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 17 * t))) * .035
    if k == 'sizzle': d = n(1.3); t = np.arange(d) / SR; return bp(R.normal(0, 1, d), 'highpass', 3500) * (.5 + .5 * R.uniform(0, 1, d // 200 + 1).repeat(200)[:d]) * np.minimum(1, t / .03) * np.exp(-t * 2.6) * .045
    if k == 'print': d = n(.36); t = np.arange(d) / SR; return bp(bp(R.normal(0, 1, d), 'highpass', 1200), 'lowpass', 5200) * (np.sin(2 * np.pi * 46 * t) > .1) * np.minimum(1, t / .01) * np.minimum(1, (.36 - t) / .03) * .06 + .012 * np.sin(2 * np.pi * 420 * t) * (np.sin(2 * np.pi * 46 * t) > .1)
    if k == 'rip': d = n(.7); t = np.arange(d) / SR; return bp(R.normal(0, 1, d), 'highpass', 1500) * (.4 + .6 * (R.uniform(0, 1, d // 300 + 1).repeat(300)[:d] > .35)) * np.minimum(1, t / .02) * np.exp(-t * 3.5) * .16
    if k == 'page': d = n(.42); t = np.arange(d) / SR; return bp(bp(R.normal(0, 1, d), 'highpass', 900), 'lowpass', 5200) * np.sin(np.pi * t / .42) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 21 * t)) * .11


def mix(voice, sfx, T, mood, out, seed=1):
    v, sr = sf.read(voice); v = v.mean(1) if v.ndim > 1 else v
    v = resample_poly(v, SR, sr) if sr != SR else v; v = bp(v, 'highpass', 75); v = v / np.abs(v).max()
    pr = bp(v, 'bandpass', [2600, 6500]); v = v + .16 * pr                                   # presence
    env = np.sqrt(np.maximum(1e-9, fftconvolve(v ** 2, np.ones(882) / 882, 'same'))); g = np.minimum(1, (.16 / np.maximum(env, .16)) ** .35); v = v * g; v = v / np.abs(v).max() * .92   # gentle levelling
    N = int(T * SR); V = np.zeros(N); V[:min(N, len(v))] = v[:N]
    m = audio.Mix(T)
    for t, k, gn in sfx:
        if not 0 <= t < T: continue
        y = own(k)
        if y is None: m.sfx(k, t, gn * .62)
        else: m.add(m.fx, y, t, gn)
    M = music(T, mood, seed); duck = fftconvolve(np.abs(V), np.ones(13230) / 13230, 'same'); duck = 1 - .55 * np.clip(duck / (duck.max() or 1) * 2.2, 0, 1)
    M = M / np.abs(M).max() * .2 * duck[:len(M), None]; F = m.fx[:N] * .5
    st = np.stack([V + F, V + np.roll(F, 380)], 1); st[:len(M)] += M; st = np.tanh(st * .98)
    sf.write(out + '.raw.wav', st.astype(np.float32), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.raw.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', '48000', out], check=True); os.remove(out + '.raw.wav')
