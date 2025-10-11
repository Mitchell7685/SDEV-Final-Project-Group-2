"""
Small delegator: running `python app.py` will start the main application
defined in `vol_app.py`. This avoids accidentally running the lightweight
placeholder app that doesn't include login/DB routes.
"""

from vol_app import vol_app as app

if __name__ == '__main__':
    app.run(debug=True)




