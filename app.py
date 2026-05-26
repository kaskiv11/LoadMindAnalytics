"""
LoadMind Analytics - Compatibility Entrypoint

This file preserves the legacy `python app.py` startup command by launching
Flask backend from `flask_app.py`.
"""

import os

from flask_app import app


if __name__ == '__main__':
    debug_mode = os.environ.get('LOADMIND_DEBUG', '0') == '1'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)
