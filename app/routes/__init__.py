"""화면 묶음을 앱에 붙인다."""

from __future__ import annotations

from flask import Flask

from .guides import guides_bp
from .pages import pages_bp
from .ski import ski_bp
from .static_routes import static_bp


def register_routes(app: Flask) -> None:
    app.register_blueprint(static_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(ski_bp)
    app.register_blueprint(guides_bp)
