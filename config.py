"""
Configuration data for graphene analysis
"""

REFERENCE_DATA = {
    'monolayer': {
        'color': '#00FF00',  # Green
        'contrast_range': (0.03, 0.085),
        'mean': 0.0575,
        'display_name': 'Monolayer'
    },
    'bilayer': {
        'color': '#0000FF',  # Blue
        'contrast_range': (0.085, 0.16),
        'mean': 0.1225,
        'display_name': 'Bilayer'
    },
    'trilayer': {
        'color': '#FF0000',  # Red
        'contrast_range': (0.16, 0.25),
        'mean': 0.205,
        'display_name': 'Trilayer'
    },
    'multilayer': {
        'color': '#FFA500',  # Orange
        'contrast_range': (0.25, 0.5),  # You can adjust this range
        'mean': 0.375,  # Midpoint of the range
        'display_name': 'Multilayer (>3)'
    }
}
