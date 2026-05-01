from flask import Blueprint

applications = Blueprint('applications', __name__)

from app.applications import routes
