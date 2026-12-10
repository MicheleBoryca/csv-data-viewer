# CSV Data Viewer

Fall 2026 — Introduction to Cloud Computing (AWS), individual term project.

A small Flask application that uploads CSV datasets to Amazon S3, reads them back, displays a preview and calculates basic numeric summaries. Amazon EC2 hosts the application; Boto3 provides S3 integration. No database or embedded AWS credentials are required.

## Architecture

Browser → Flask / Waitress on EC2 → Boto3 → private S3 bucket

- `PutObject`: store a validated CSV under `uploads/` with a unique key.
- `GetObject`: retrieve the saved CSV for parsing and display.
- `ListObjectsV2`: show saved datasets, including after application restart.

## Source files

- `app.py`: Flask routes, validation and error handling.
- `csv_tools.py`: CSV parsing and numeric summaries.
- `storage.py`: S3 storage operations.
- `templates/index.html`: web interface.
- `requirements.txt`: Python dependencies.
- `sample_sales.csv`: fictional sample dataset.
- `tests/`: unit tests (S3 calls are simulated with Botocore Stubber).

## Deployment on AWS

1. Start your AWS Academy Learner Lab if applicable. Choose an allowed region (examples use `us-east-2`, Ohio).
2. Create an S3 general-purpose bucket with a globally unique name in that region. Keep Block Public Access enabled, ACLs disabled, default SSE-S3 encryption and versioning disabled for this short lab.
3. Launch an Amazon Linux 2023 EC2 instance (small lab-permitted type such as t3.micro), with a public IPv4 address, default VPC/public subnet, and an IAM instance profile that permits S3 access. In Learner Lab, use the existing `LabInstanceProfile` or equivalent if available. In a normal AWS account use a dedicated EC2 role with `s3:ListBucket` for the bucket and `s3:PutObject`/`s3:GetObject` on the `uploads/*` objects. Do not put credentials in code. See [AWS IAM roles](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html).
4. In the security group, allow TCP 22 from the region's EC2 Instance Connect managed prefix list (`com.amazonaws.us-east-2.ec2-instance-connect` for Ohio); allow TCP 8000 from your own IP (My IP). Keep outbound access enabled. Do not open MySQL or make the S3 bucket public. See [EC2 Instance Connect prerequisites](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-connect-prerequisites.html).
5. Connect through EC2 → Instances → Connect → EC2 Instance Connect, username `ec2-user`.
6. Publish these source files (not the ZIP itself) in an accessible GitHub repository, and run the commands below on EC2. Replace the repository URL and bucket name with your actual values.

```bash
sudo dnf install -y git python3 python3-pip
git clone https://github.com/YOUR-USERNAME/csv-data-viewer.git
cd csv-data-viewer
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export AWS_REGION=us-east-2
export S3_BUCKET=YOUR-ACTUAL-BUCKET-NAME
aws s3api list-objects-v2 --bucket "$S3_BUCKET" --prefix uploads/ --region "$AWS_REGION"
python -m unittest discover -s tests -v
waitress-serve --host=0.0.0.0 --port=8000 --call app:create_app
```

Keep the terminal open during the demo. Browse to `http://YOUR-EC2-PUBLIC-IP:8000` from the IP allowed by the security group. Upload `sample_sales.csv`. The expected dataset has 6 rows, 4 columns, 60 total units and $1,080 total sales ($180 average). Open the S3 console, open the bucket and `uploads/` prefix, and verify the saved object. Return to the app home page and reopen the dataset to demonstrate retrieval.

## Local development (optional)

Use Python 3.9+ and an existing AWS CLI profile with access to the same bucket. On Windows PowerShell in the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:AWS_REGION = 'us-east-2'
$env:S3_BUCKET = 'YOUR-ACTUAL-BUCKET-NAME'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\waitress-serve.exe --host=127.0.0.1 --port=8000 --call app:create_app
```

Open http://127.0.0.1:8000. Local development still needs valid AWS credentials for the live app; unit tests do not.

## Limitations

This is a short-lived classroom demonstration, not a production service. It has no authentication or HTTPS. Restrict browser access to your IP and use fictional data only. Files must be UTF-8 CSV with headers, at most 1 MB, 10,000 data rows and 50 columns. The preview displays the first 100 rows; summaries cover the whole accepted dataset. Blank numeric values are ignored; only fully numeric nonblank columns are summarized. Numeric IDs can appear in summaries. Files remain in S3 until removed through the AWS console.

## Cleanup

After recording the final demo and confirming submission, terminate the project EC2 instance, empty and delete the project bucket, and remove project-only security groups/roles if appropriate. Do not delete shared lab roles or unrelated resources. Check for leftover project EBS volumes or snapshots.
