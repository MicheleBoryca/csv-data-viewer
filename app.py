"""CSV Data Viewer: Flask routes and S3 integration."""
import os
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from csv_tools import analyze_csv, MAX_BYTES
from storage import S3Storage


def create_app(storage=None):
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = MAX_BYTES + 65536
    if storage is None:
        bucket = os.environ.get('S3_BUCKET')
        if not bucket:
            raise RuntimeError('Set the S3_BUCKET environment variable before starting the app.')
        storage = S3Storage(boto3.client('s3', region_name=os.environ.get('AWS_REGION', 'us-east-2')), bucket)

    def page(dataset=None, filename=None, error=None, status=200):
        try:
            files = storage.list_files()
        except (ClientError, BotoCoreError):
            app.logger.exception('Unable to list S3 objects')
            files = []
            error = error or 'Could not list S3 datasets. Check AWS permissions and bucket settings.'
            status = 503
        return render_template('index.html', files=files, dataset=dataset, filename=filename, error=error), status

    @app.get('/')
    def index():
        return page()

    @app.post('/upload')
    def upload():
        file = request.files.get('file')
        if file is None or not file.filename or not file.filename.lower().endswith('.csv'):
            return page(error='Please select a CSV file.', status=400)
        filename = secure_filename(file.filename)
        if not filename.lower().endswith('.csv'):
            return page(error='Choose a CSV file with a valid filename.', status=400)
        data = file.stream.read(MAX_BYTES + 1)
        try:
            analyze_csv(data)  # Validate before uploading.
            key = storage.save(filename, data)
            return redirect(url_for('view', key=key))  # Re-read the saved object from S3.
        except ValueError as exc:
            return page(error=str(exc), status=400)
        except (ClientError, BotoCoreError):
            app.logger.exception('S3 upload failed')
            return page(error='S3 upload failed. Check the EC2 IAM role and bucket settings.', status=503)

    @app.get('/view')
    def view():
        key = request.args.get('key', '')
        try:
            dataset = analyze_csv(storage.read(key))
            return page(dataset=dataset, filename=storage.display_name(key))
        except ValueError as exc:
            return page(error=str(exc), status=400)
        except (ClientError, BotoCoreError):
            app.logger.exception('S3 retrieval failed')
            return page(error='Could not retrieve this dataset from S3.', status=503)

    @app.errorhandler(413)
    def too_large(_error):
        return page(error='The upload is too large. Choose a CSV file under 1 MB.', status=413)

    return app
