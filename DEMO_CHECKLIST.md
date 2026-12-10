# Final demo recording checklist

Suggested sequence (no minimum duration specified in the supplied instructions).

1. **Introduction and roles (5 points):** Introduce yourself as the sole developer responsible for AWS setup, application code, testing, deployment and documentation.
2. **AWS services (5 points):** Explain EC2 hosts the Python application and S3 stores CSV objects. Boto3 communicates with S3 using the EC2 instance profile.
3. **Highlights (10 points):** Describe upload, validation, cloud storage, table preview, summary statistics and reopening a stored file. Show the simple architecture.
4. **Deployment walkthrough (10 points):** Show your source repository and README. Show the EC2 instance, its IAM instance profile and security group, S3 bucket configuration, and the dependency installation and environment/start commands from the README. Do not display secrets.
5. **Working demo (10 points):** In the browser at the EC2 public IP, upload sample_sales.csv, show the rows and numeric summaries, and verify the object under uploads/ in the S3 console. Return to the home page and reopen the dataset from S3. Optionally show that an invalid file is rejected.

Only describe features as working after testing them yourself. Submit the video (Canvas/YuJa as instructed) and the actual source-code repository link. Clean up project resources after recording and confirming submission.
