"""Store and retrieve CSV objects using the EC2 instance's AWS credentials."""
import uuid

PREFIX = 'uploads/'


class S3Storage:
    def __init__(self, client, bucket):
        self.client = client
        self.bucket = bucket

    def save(self, filename, data):
        key = PREFIX + uuid.uuid4().hex + '-' + filename
        self.client.put_object(Bucket=self.bucket, Key=key, Body=data, ContentType='text/csv')
        return key

    def read(self, key):
        if not key.startswith(PREFIX) or not key.lower().endswith('.csv'):
            raise ValueError('Invalid dataset key.')
        body = self.client.get_object(Bucket=self.bucket, Key=key)['Body']
        try:
            return body.read(1024 * 1024 + 1)
        finally:
            body.close()

    def list_files(self):
        files = []
        for page in self.client.get_paginator('list_objects_v2').paginate(Bucket=self.bucket, Prefix=PREFIX):
            for obj in page.get('Contents', []):
                key = obj['Key']
                if key.lower().endswith('.csv'):
                    files.append({'key': key, 'name': self.display_name(key), 'modified': obj['LastModified']})
        return sorted(files, key=lambda f: f['modified'], reverse=True)

    @staticmethod
    def display_name(key):
        return key.rsplit('/', 1)[-1].split('-', 1)[-1]
