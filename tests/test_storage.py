import io
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
import boto3
from botocore.stub import Stubber
from botocore.response import StreamingBody
from storage import S3Storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.client = boto3.client('s3', region_name='us-east-2', aws_access_key_id='testing', aws_secret_access_key='testing')
        self.stub = Stubber(self.client)
        self.storage = S3Storage(self.client, 'demo-bucket')
        self.stub.activate()
        self.addCleanup(self.stub.deactivate)

    def test_put(self):
        with patch('storage.uuid.uuid4') as uuid:
            uuid.return_value.hex = '123'
            self.stub.add_response('put_object', {}, {'Bucket':'demo-bucket','Key':'uploads/123-sales.csv','Body':b'a\n1','ContentType':'text/csv'})
            self.assertEqual(self.storage.save('sales.csv', b'a\n1'), 'uploads/123-sales.csv')
        self.stub.assert_no_pending_responses()

    def test_get(self):
        data = b'a\n1'
        self.stub.add_response('get_object', {'Body':StreamingBody(io.BytesIO(data),len(data))}, {'Bucket':'demo-bucket','Key':'uploads/123-sales.csv'})
        self.assertEqual(self.storage.read('uploads/123-sales.csv'), data)
        self.stub.assert_no_pending_responses()

    def test_list(self):
        self.stub.add_response('list_objects_v2', {'Contents':[{'Key':'uploads/123-sales.csv','LastModified':datetime.now(timezone.utc)}]}, {'Bucket':'demo-bucket','Prefix':'uploads/'})
        self.assertEqual(self.storage.list_files()[0]['name'],'sales.csv')
        self.stub.assert_no_pending_responses()

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            self.storage.read('private.txt')
