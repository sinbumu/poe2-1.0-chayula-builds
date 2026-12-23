"""Small line icons, drawn on a 24px grid."""
PATHS = {
    'mana': 'M12 2C9 7 5 10 5 15a7 7 0 0 0 14 0c0-5-4-8-7-13zM8 15a4 4 0 0 0 4 4',
    'quiver': 'M10 8l7 4-6 10-7-4zM8 11l7 4M12 9l4-7m-1 9 5-7m-4-2-3 1m3-1 1 3m3-1-3 1m3-1 1 3',
    'out': 'M5 19 19 5M6 5h13v13',
    'next': 'm9 5 7 7-7 7',
    'arrow': 'M3 12h18m-7-7 7 7-7 7',
    'map': 'm2 5 7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17M15 5v17',
    'star': 'm12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3Z',
    'date': 'M3 5h18v16H3ZM7 3v4m10-4v4M3 10h18',
    'chart': 'M3 20h18M5 16v-5m7 5V4m7 12V8',
    'compare': 'M4 7h16l-4-4m4 14H4l4 4',
    'life': 'M12 21 3 12C-2 5 7 0 12 7c5-7 14-2 9 5ZM6 11h3l2-2 2 5 2-3h3',
    'es': 'm12 2 9 4v5q0 6-9 11-9-5-9-11V6ZM12 6l5 2v3q0 4-5 6Z',
    'evasion': 'M3 21 17 7M5 19l1-8 8-8q7-3 7 4l-1 4-2 2h-4l2 2-3 3Z',
    'fire': 'M12 2c1 6-8 7-8 13a8 8 0 0 0 16 0q0-4-3-7l-1 4Q16 6 12 2ZM9 20q-2-3 3-7 5 5 3 7',
    'ice': 'M12 1v22M3 7l18 10M3 17 21 7M9 3l3 3 3-3M9 21l3-3 3 3M3 11l4-2-1-4m12 14-1-4 4-2M3 13l4 2-1 4M18 5l-1 4 4 2',
    'bolt': 'M14 1 4 14h7l-1 9 10-14h-7Z',
    'chaos': 'M11 2 4 9l6 6 4-4-2-2m1 13 7-7-6-6-4 4 2 2M2 13l7 7m6-16 7 7',
    'gem': 'M2 9 7 3h10l5 6-10 12ZM2 9h20M7 3l1 6 4 12 4-12 1-6M8 9l4-6 4 6',
    'gear': 'M8 3q4 7 8 0l6 4-3 5-2-1v10H7V11l-2 1-3-5ZM8 3q-1 6 4 7 5-1 4-7M7 17l5 2 5-2',
    'info': 'M22 12a10 10 0 1 0-20 0 10 10 0 0 0 20 0M12 11v6m0-10v.3',
    'book': 'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1Zm0 0v14',
    'bow': 'M3 3C6 14 10 18 21 21L3 3ZM4 20 20 4M15 4h5v5M3 16l1 4 4 1',
    'boots': 'M5 3h10l-1 10 6 3q2 1 1 5H4l1-8ZM5 7h10M5 11h9M4 18h16',
    'gloves': 'M6 20l-4-9q0-3 3-1l2 3V5q1-3 3-1v6-7q2-3 3 0v7-6q2-2 3 0v7-4q2-2 3 0v8l-3 5ZM6 17h11',
    'target': 'M21 12a9 9 0 1 0-9 9 9 9 0 0 0 9-9ZM16 12a4 4 0 1 0-4 4 4 4 0 0 0 4-4ZM12 12 22 2m-1 5h-4V3',
}


def icon(name):
    return (f'<svg class="i {name}" aria-hidden="true" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
            f'stroke-linejoin="round"><path d="{PATHS[name]}"/></svg>')
